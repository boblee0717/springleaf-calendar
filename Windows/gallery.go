package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"image"
	"image/jpeg"
	"io"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

const maxArtwork = 12 << 20

var rawGallery = regexp.MustCompile(`^https://raw\.githubusercontent\.com/boblee0717/springleaf-calendar/[0-9a-f]{40}/art/$`)
var artName = regexp.MustCompile(`^[a-zA-Z0-9_-]{1,100}$`)
var validSHA = regexp.MustCompile(`^[0-9a-f]{64}$`)

type artwork struct {
	SHA256 string `json:"sha256"`
	Bytes  int64  `json:"bytes"`
}
type catalog struct {
	BaseURL string             `json:"baseURL"`
	Items   map[string]artwork `json:"items"`
}

func parseCatalog(raw []byte) (catalog, error) {
	var list catalog
	if err := json.Unmarshal(raw, &list); err != nil {
		return list, err
	}
	if !rawGallery.MatchString(list.BaseURL) || len(list.Items) == 0 {
		return list, errors.New("插画目录地址无效")
	}
	for id, item := range list.Items {
		if !artName.MatchString(id) || !validSHA.MatchString(item.SHA256) || item.Bytes <= 0 || item.Bytes > maxArtwork {
			return list, fmt.Errorf("插画目录条目无效 %q", id)
		}
	}
	return list, nil
}

func (item artwork) decode(b []byte) (image.Image, error) {
	if int64(len(b)) != item.Bytes {
		return nil, errors.New("插画文件大小不符")
	}
	sum := sha256.Sum256(b)
	if hex.EncodeToString(sum[:]) != item.SHA256 {
		return nil, errors.New("插画校验失败")
	}
	header, err := jpeg.DecodeConfig(bytes.NewReader(b))
	if err != nil || header.Width != 2560 || header.Height != 1440 {
		return nil, errors.New("插画尺寸不符")
	}
	img, err := jpeg.Decode(bytes.NewReader(b))
	if err != nil {
		return nil, err
	}
	if img.Bounds() != image.Rect(0, 0, 2560, 1440) {
		return nil, errors.New("插画解码大小不符")
	}
	return img, nil
}

// One private cache is shared by the application's preview, desktop and .scr.
// The immutable manifest is embedded; never follow redirects to another origin.
type gallery struct {
	catalog
	starter fs.FS
	dir     string
	mirror  string
	client  *http.Client
	retry   time.Duration
	timeout time.Duration
}

func newGallery(list catalog, starter fs.FS, dir string, transport http.RoundTripper) *gallery {
	if transport == nil {
		t := http.DefaultTransport.(*http.Transport).Clone()
		t.Proxy = nil
		t.DisableCompression = true
		t.MaxConnsPerHost = 1
		t.IdleConnTimeout = 30 * time.Second
		transport = t
	}
	return &gallery{catalog: list, starter: starter, dir: dir, retry: 700 * time.Millisecond, timeout: 10 * time.Second,
		client: &http.Client{Transport: transport, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}}
}

var bundledCatalog = loadOnce(func() (catalog, error) {
	data, err := paintings.ReadFile("data/gallery.json")
	if err != nil {
		return catalog{}, err
	}
	return parseCatalog(data)
})

func openGallery(dir string) (*gallery, error) {
	manifest, err := bundledCatalog()
	if err != nil {
		return nil, err
	}
	starter, err := fs.Sub(paintings, "data/starter")
	if err != nil {
		return nil, err
	}
	store := newGallery(manifest, starter, dir, nil)
	store.mirror = mirrorOrigin()
	return store, nil
}

// Tests and offline export use no OS cache or network. The Windows GUI
// explicitly supplies its user directory when starting its message loop.
var offlineGallery = loadOnce(func() (*gallery, error) { return openGallery("") })

func (g *gallery) cacheFile(id string) string {
	return filepath.Join(g.dir, g.Items[id].SHA256+".jpg")
}
func (g *gallery) local(id string) (image.Image, error) {
	item, ok := g.Items[id]
	if !ok {
		return nil, errors.New("插画未列入目录")
	}
	if b, err := fs.ReadFile(g.starter, id+".jpg"); err == nil {
		if img, err := item.decode(b); err == nil {
			return img, nil
		}
	}
	if g.dir == "" {
		return nil, fs.ErrNotExist
	}
	f, err := os.Open(g.cacheFile(id))
	if err != nil {
		return nil, err
	}
	b, err := io.ReadAll(io.LimitReader(f, item.Bytes+1))
	f.Close()
	if err != nil {
		return nil, err
	}
	return item.decode(b)
}

func sleepUntil(ctx context.Context, d time.Duration) error {
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-time.After(d):
		return nil
	}
}

// Exclusive creation serializes cache fills across the application and the
// separate screen saver process. Reclaim abandoned locks after a crash.
func (g *gallery) acquire(ctx context.Context) (func(), error) {
	if g.dir == "" {
		return nil, errors.New("插画缓存不可用")
	}
	if err := os.MkdirAll(g.dir, 0700); err != nil {
		return nil, err
	}
	name := filepath.Join(g.dir, "download.lock")
	for {
		file, err := os.OpenFile(name, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if err == nil {
			info, _ := file.Stat()
			file.Close()
			return func() {
				if current, e := os.Stat(name); e == nil && info != nil && os.SameFile(info, current) {
					os.Remove(name)
				}
			}, nil
		}
		if !os.IsExist(err) {
			return nil, err
		}
		if s, e := os.Stat(name); e == nil && time.Since(s.ModTime()) > 90*time.Second {
			os.Remove(name)
		}
		if err := sleepUntil(ctx, 250*time.Millisecond); err != nil {
			return nil, err
		}
	}
}

func (g *gallery) download(ctx context.Context, id string, mirror bool) (image.Image, error) {
	item, ok := g.Items[id]
	if !ok {
		return nil, errors.New("插画未列入目录")
	}
	url := g.BaseURL + id + ".jpg"
	if mirror {
		path := strings.Split(strings.TrimSuffix(g.BaseURL, "/art/"), "/")
		url = g.mirror + "/art/" + path[len(path)-1] + "/" + id + ".jpg"
	}
	request, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return nil, err
	}
	response, err := g.client.Do(request)
	if err != nil {
		return nil, err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("插画服务器返回 %d", response.StatusCode)
	}
	if response.ContentLength >= 0 && response.ContentLength != item.Bytes {
		return nil, errors.New("插画文件长度不符")
	}
	data, err := io.ReadAll(io.LimitReader(response.Body, item.Bytes+1))
	if err != nil {
		return nil, err
	}
	img, err := item.decode(data)
	if err != nil {
		return nil, err
	}
	if err = ctx.Err(); err != nil {
		return nil, err
	}
	if err = saveAtomic(g.cacheFile(id), func(w io.Writer) error { _, e := w.Write(data); return e }); err != nil {
		return nil, err
	}
	return img, nil
}

func (g *gallery) fetch(ctx context.Context, id string) (image.Image, error) {
	if _, ok := g.Items[id]; !ok {
		return nil, errors.New("插画未列入目录")
	}
	if img, err := g.local(id); err == nil {
		return img, nil
	}
	ctx, cancel := context.WithTimeout(ctx, 70*time.Second)
	defer cancel()
	release, err := g.acquire(ctx)
	if err != nil {
		return nil, err
	}
	defer release()
	// A second process may already have fetched this exact file.
	if img, e := g.local(id); e == nil {
		return img, nil
	}
	if g.mirror != "" {
		attempt, stop := context.WithTimeout(ctx, g.timeout)
		img, fetchErr := g.download(attempt, id, true)
		stop()
		if fetchErr == nil {
			return img, nil
		}
		if ctx.Err() != nil {
			return nil, ctx.Err()
		}
	}
	for n := 0; n < 3; n++ {
		if n != 0 {
			if err = sleepUntil(ctx, g.retry*time.Duration(1<<(n-1))); err != nil {
				return nil, err
			}
		}
		attempt, stop := context.WithTimeout(ctx, g.timeout)
		var img image.Image
		img, err = g.download(attempt, id, false)
		stop()
		if err == nil {
			return img, nil
		}
		if ctx.Err() != nil {
			return nil, ctx.Err()
		}
	}
	return nil, err
}

// Match ink brightness so a light caption is never laid on a light substitute.
// Prefer the same theme and similar palette over an unrelated illustration.
func sameTone(a, b calendarRow) bool {
	light := func(c uint32) bool {
		return 299*(c>>16&255)+587*(c>>8&255)+114*(c&255) > 128000
	}
	return light(a.Colors[0]) == light(b.Colors[0])
}
func (g *gallery) substitute(rows []calendarRow, index int) (image.Image, error) {
	if len(rows) < 32 {
		return nil, errors.New("预置插画不足")
	}
	row := rows[index]
	// Start at a different local picture for each page rather than repeating
	// one substitute over an entire offline month.
	for pass := 0; pass < 2; pass++ {
		for j := 0; j < 32; j++ {
			local := rows[(index+j)%32]
			if local.Art == row.Art || !sameTone(local, row) || (pass == 0 && local.Colors != row.Colors) {
				continue
			}
			if img, err := g.local(local.Art); err == nil {
				return img, nil
			}
		}
	}
	// Even if every starter is unavailable, the page's paper color contrasts
	// with its own lettering, including light ink in the night scenes.
	return image.NewUniform(shade(row.Colors[3])), nil
}
