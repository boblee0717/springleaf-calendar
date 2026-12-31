package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"image"
	"image/draw"
	"image/jpeg"
	"io"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"sync/atomic"
	"testing"
	"testing/fstest"
	"time"
)

type fakeTransport func(*http.Request) (*http.Response, error)

func (fn fakeTransport) RoundTrip(r *http.Request) (*http.Response, error) { return fn(r) }
func answer(data []byte) (*http.Response, error) {
	return &http.Response{StatusCode: 200, Body: io.NopCloser(bytes.NewReader(data)), ContentLength: int64(len(data))}, nil
}
func fingerprint(b []byte) artwork {
	return artwork{SHA256: fmt.Sprintf("%x", sha256.Sum256(b)), Bytes: int64(len(b))}
}

// Use a real embedded JPEG as the wire fixture. Neither a localhost listener
// nor an external service is required. All requests use a fake RoundTripper.
func fixture(t *testing.T) (*gallery, artRequest, []byte) {
	t.Helper()
	library, err := openGallery(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	library.mirror = ""
	items := make(map[string]artwork, len(library.Items))
	for id, entry := range library.Items {
		items[id] = entry
	}
	library.Items = items
	rows, err := loadSongs()
	if err != nil {
		t.Fatal(err)
	}
	key := artRequest{rows[32].Key, choiceJay, rows[32].Art}
	if _, e := fs.Stat(library.starter, key.Art+".jpg"); !os.IsNotExist(e) {
		t.Fatal("expected a non-starter artwork")
	}
	b, err := fs.ReadFile(library.starter, rows[0].Art+".jpg")
	if err != nil {
		t.Fatal(err)
	}
	library.Items[key.Art] = fingerprint(b)
	library.client.Transport = fakeTransport(func(*http.Request) (*http.Response, error) { return nil, errors.New("unexpected request") })
	library.retry = time.Millisecond
	return library, key, b
}

func TestPublicManifestOnly(t *testing.T) {
	g, key, _ := fixture(t)
	c := g.catalog
	for _, base := range []string{"http://example.org/", "https://raw.githubusercontent.com/boblee0717/springleaf-calendar/main/art/", g.BaseURL + "../", "https://user:password@example.com/"} {
		c.BaseURL = base
		b, _ := json.Marshal(c)
		if _, e := parseCatalog(b); e == nil {
			t.Fatal("unsafe URL accepted", base)
		}
	}
	c.BaseURL = g.BaseURL
	c.Items["../image"] = c.Items[key.Art]
	b, _ := json.Marshal(c)
	if _, e := parseCatalog(b); e == nil {
		t.Fatal("unsafe name accepted")
	}
}

func TestSingleDownloadAndAtomicCache(t *testing.T) {
	g, key, data := fixture(t)
	var calls atomic.Int32
	g.client.Transport = fakeTransport(func(r *http.Request) (*http.Response, error) {
		if r.URL.String() != g.BaseURL+key.Art+".jpg" || r.Method != "GET" || r.URL.User != nil || r.Header.Get("Authorization") != "" || r.Header.Get("Cookie") != "" {
			t.Errorf("unexpected request %v", r)
		}
		calls.Add(1)
		time.Sleep(40 * time.Millisecond)
		return answer(data)
	})
	other := *g
	done := make(chan error, 2)
	for _, lib := range []*gallery{g, &other} {
		go func(store *gallery) { _, err := store.fetch(context.Background(), key.Art); done <- err }(lib)
	}
	for i := 0; i < 2; i++ {
		if err := <-done; err != nil {
			t.Fatal(err)
		}
	}
	if calls.Load() != 1 {
		t.Fatalf("duplicate requests: %d", calls.Load())
	}
	files, err := os.ReadDir(g.dir)
	if err != nil || len(files) != 1 || files[0].Name() != filepath.Base(g.cacheFile(key.Art)) {
		t.Fatal("unexpected cache contents", files, err)
	}
	corrupted := bytes.Clone(data)
	corrupted[len(corrupted)/2] ^= 1
	if err := os.WriteFile(g.cacheFile(key.Art), corrupted, 0600); err != nil {
		t.Fatal(err)
	}
	if _, e := g.local(key.Art); e == nil {
		t.Fatal("accepted corrupt cache")
	}
	if _, e := g.fetch(context.Background(), key.Art); e != nil || calls.Load() != 2 {
		t.Fatal("bad cache not repaired", e)
	}
	if _, e := g.local(key.Art); e != nil {
		t.Fatal("failed to read repaired file", e)
	}
}

func TestRejectInvalidArtwork(t *testing.T) {
	g, key, data := fixture(t)
	correct := fingerprint(data)
	var small bytes.Buffer
	if err := jpeg.Encode(&small, image.NewRGBA(image.Rect(0, 0, 25, 14)), nil); err != nil {
		t.Fatal(err)
	}
	broken := append([]byte(nil), data[:len(data)/3]...)
	wrong := bytes.Clone(data)
	wrong[100] ^= 1
	for name, tt := range map[string]struct {
		wire []byte
		item artwork
	}{
		"hash": {wrong, correct}, "length": {data[:len(data)-1], correct}, "dimensions": {small.Bytes(), fingerprint(small.Bytes())},
		"truncation": {broken, fingerprint(broken)},
	} {
		g.Items[key.Art] = tt.item
		g.client.Transport = fakeTransport(func(*http.Request) (*http.Response, error) { return answer(tt.wire) })
		if _, e := g.fetch(context.Background(), key.Art); e == nil {
			t.Fatal(name, "accepted")
		}
		if _, e := os.Stat(g.cacheFile(key.Art)); !os.IsNotExist(e) {
			t.Fatal(name, "invalid file persisted")
		}
	}
	var hits int
	g.client.Transport = fakeTransport(func(r *http.Request) (*http.Response, error) {
		hits++
		if r.URL.Host != "raw.githubusercontent.com" {
			t.Fatal("redirect followed")
		}
		return &http.Response{StatusCode: 302, Body: http.NoBody, Header: http.Header{"Location": []string{"https://example.org/bad.jpg"}}}, nil
	})
	if _, err := g.fetch(context.Background(), key.Art); err == nil || hits != 3 {
		t.Fatal("invalid response or retry count", hits, err)
	}
}

func waitResult(t *testing.T, l *artLoader, now time.Time, key artRequest) *artResult {
	t.Helper()
	deadline := time.Now().Add(10 * time.Second)
	for time.Now().Before(deadline) {
		if r := l.poll(now, key); r != nil {
			return r
		}
		if l.done == nil {
			return nil
		}
		time.Sleep(5 * time.Millisecond)
	}
	t.Fatal("background fetch failed to settle")
	return nil
}

func TestOfflineThenOnline(t *testing.T) {
	g, key, data := fixture(t)
	day, err := time.Parse(time.DateOnly, key.Date)
	if err != nil {
		t.Fatal(err)
	}
	offline, err := g.localFrame(day, key.Theme)
	if err != nil || offline.missing != key {
		t.Fatal("offline page failed", err)
	}
	// The cached substitute must use the requested day's own caption and date,
	// not the caption on the page that donated the background.
	rows, _ := loadSongs()
	backdrop, err := g.substitute(rows, dayNumber(day))
	if err != nil {
		t.Fatal(err)
	}
	correct, err := composePage(day, key.Theme, backdrop)
	if err != nil || !bytes.Equal(makeDIB(correct).data, offline.data) {
		t.Fatal("wrong date or caption")
	}
	var hits atomic.Int32
	g.timeout = 10 * time.Millisecond
	g.client.Transport = fakeTransport(func(r *http.Request) (*http.Response, error) {
		hits.Add(1)
		<-r.Context().Done()
		return nil, r.Context().Err()
	})
	l := artLoader{library: g}
	defer l.close()
	now := time.Now()
	if waitResult(t, &l, now, key) != nil || hits.Load() != 3 || l.note(key) == "" {
		t.Fatal("expected offline status with retries", hits.Load())
	}
	if l.poll(now.Add(40*time.Second), key) != nil || l.done != nil {
		t.Fatal("retry interval ignored")
	}
	g.timeout = 3 * time.Second
	g.client.Transport = fakeTransport(func(r *http.Request) (*http.Response, error) { hits.Add(1); return answer(data) })
	result := waitResult(t, &l, now.Add(61*time.Second), key)
	if result == nil || result.key != key || result.page == nil || result.page.missing.Art != "" {
		t.Fatal("expected replacement with verified artwork")
	}
	after, err := g.localFrame(day, key.Theme)
	if err != nil || after.missing.Art != "" || !bytes.Equal(after.data, result.page.data) || hits.Load() != 4 {
		t.Fatal("cache/replacement mismatch", err)
	}
	if bytes.Equal(after.data, offline.data) {
		t.Fatal("fixture does not distinguish real artwork from substitute")
	}

	// Simulate a late result after browsing away or switching themes.
	stale := key
	stale.Theme = choiceMao
	l.done = make(chan artResult, 1)
	l.active = key
	l.stop = func() {}
	l.done <- *result
	if r := l.poll(now, stale); r != nil {
		t.Fatal("late result for another theme accepted")
	}
}

func TestUnavailableArtKeepsDateAndText(t *testing.T) {
	original := bundledCatalog
	bundledCatalog = func() (catalog, error) { return parseCatalog([]byte(`{"baseURL":"invalid"}`)) }
	defer func() { bundledCatalog = original }()
	loader := newArtLoader(t.TempDir())
	defer loader.close()
	for _, theme := range []string{choiceMao, choiceJay} {
		rows, err := calendarFor(theme)
		if err != nil {
			t.Fatal(err)
		}
		// Include both light ink on dark paper and dark ink on light paper.
		for _, i := range []int{3, 32, 365} {
			day, err := time.ParseInLocation(time.DateOnly, rows[i].Key, time.FixedZone("UTC+14", 14*3600))
			if err != nil {
				t.Fatal(err)
			}
			page, key, err := loader.library.localPage(day, theme)
			if err != nil || key != (artRequest{rows[i].Key, theme, rows[i].Art}) {
				t.Fatal("missing fallback", key, err)
			}
			if loader.poll(day, key) != nil || loader.done != nil || loader.note(key) == "" {
				t.Fatal("invalid manifest must not schedule any download")
			}
			colors := rows[i].Colors
			want := image.NewRGBA(image.Rect(0, 0, 2560, 1440))
			draw.Draw(want, want.Bounds(), image.NewUniform(shade(colors[3])), image.Point{}, draw.Src)
			if err = drawHeader(want, day, shade(colors[0]), shade(colors[1]), shade(colors[2]), shade(colors[3])); err != nil {
				t.Fatal(err)
			}
			caption, err := loadText(theme, i)
			if err != nil {
				t.Fatal(err)
			}
			draw.Draw(want, caption.Bounds().Add(image.Pt(238, 395)), caption, image.Point{}, draw.Over)
			got, ok := page.(*image.RGBA)
			if !ok || got.Bounds() != want.Bounds() || !bytes.Equal(got.Pix, want.Pix) {
				t.Fatal("wrong date, layout or caption on paper", key)
			}
		}
	}
}

func TestCorruptArtRecoversFromPaper(t *testing.T) {
	g, key, data := fixture(t)
	day, err := time.Parse(time.DateOnly, key.Date)
	if err != nil {
		t.Fatal(err)
	}
	broken := bytes.Clone(data)
	broken[len(broken)/2] ^= 1
	g.starter = fstest.MapFS{key.Art + ".jpg": {Data: broken}}
	if err := os.WriteFile(g.cacheFile(key.Art), broken, 0600); err != nil {
		t.Fatal(err)
	}
	frame, err := g.localFrame(day, key.Theme)
	if err != nil || frame.missing != key || len(frame.data) != 2560*1440*4 {
		t.Fatal("failed to render without any usable local pictures", err)
	}
	g.client.Transport = fakeTransport(func(*http.Request) (*http.Response, error) { return answer(data) })
	loader := artLoader{library: g}
	defer loader.close()
	result := waitResult(t, &loader, time.Now(), key)
	if result == nil || result.page == nil || result.key != key || bytes.Equal(frame.data, result.page.data) {
		t.Fatal("failed to replace temporary background with verified illustration")
	}
}

func TestLateWallpaperGuard(t *testing.T) {
	_, key, _ := fixture(t)
	day, _ := time.Parse(time.DateOnly, key.Date)
	current := ""
	writes := 0
	d := desktop{dir: t.TempDir(), get: func() (string, error) { return current, nil }, set: func(path string) error { current = path; writes++; return nil }}
	d.Theme = key.Theme
	fallback := testDIB()
	fallback.missing = key
	if err := d.apply(day, fallback, true); err != nil {
		t.Fatal(err)
	}
	r := &artResult{key: key, page: testDIB()}
	if err := d.promote(day.AddDate(0, 0, 1), r); err != nil || writes != 1 {
		t.Fatal("old art applied after midnight")
	}
	d.Theme = choiceMao
	if err := d.promote(day, r); err != nil || writes != 1 {
		t.Fatal("old art applied after switch")
	}
	d.Theme = key.Theme
	if err := d.promote(day, r); err != nil || writes != 2 || d.Waiting.Art != "" {
		t.Fatal("did not upgrade selected wallpaper", err)
	}
	if err := d.apply(day, fallback, true); err != nil {
		t.Fatal(err)
	}
	current = "manually-changed"
	if err := d.promote(day, r); err != nil || writes != 3 || current != "manually-changed" {
		t.Fatal("overrode external wallpaper")
	}
	if err := d.apply(day, fallback, true); err != nil {
		t.Fatal(err)
	}
	if err := d.pause(); err != nil {
		t.Fatal(err)
	}
	if err := d.promote(day, r); err != nil || writes != 4 {
		t.Fatal("applied after pause")
	}
}
