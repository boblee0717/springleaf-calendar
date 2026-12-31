// Platform-independent command dispatch and desktop state handling.
package main

import (
	"encoding/binary"
	"encoding/json"
	"errors"
	"fmt"
	"image"
	"image/draw"
	"io"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

const title = "朝夕画历"
const (
	choiceMao = "mao"
	choiceJay = "jay"
)

func knownTheme(value string) string {
	if value == choiceJay {
		return choiceJay
	}
	return choiceMao
}
func themeName(theme string) string {
	if theme == choiceJay {
		return "周杰伦"
	}
	return "毛泽东语录"
}
func sourceLabel(theme string) string {
	if theme == choiceJay {
		return "歌曲信息"
	}
	return "语录出处"
}
func settingsDir() (string, error) {
	root, err := os.UserCacheDir()
	if err != nil {
		return "", err
	}
	return filepath.Join(root, "SpringLeaf"), nil
}

func validArticle(s string) bool {
	u, err := url.Parse(s)
	return err == nil && u.Hostname() != "" && u.User == nil && (u.Scheme == "https" || u.Scheme == "http")
}

type runMode int

const (
	interactive runMode = iota
	login
	fullScreen
	preview
	configure
	invalid
)

// Accept both "/p HANDLE" and "/p:HANDLE" used by different versions of the shell.
// Invalid preview requests must not start a full-screen window.
func parseMode(path string, args []string) (runMode, uintptr) {
	if len(args) == 0 {
		if strings.EqualFold(filepath.Ext(path), ".scr") {
			return configure, 0
		}
		return interactive, 0
	}
	flag, arg, _ := strings.Cut(strings.ToLower(strings.TrimSpace(args[0])), ":")
	if arg == "" && len(args) > 1 {
		arg = strings.TrimSpace(args[1])
	}
	var h uintptr
	if arg != "" {
		v, err := strconv.ParseUint(arg, 10, strconv.IntSize)
		if err != nil && strings.HasPrefix(strings.ToLower(arg), "0x") {
			v, err = strconv.ParseUint(arg[2:], 16, strconv.IntSize)
		}
		if err == nil {
			h = uintptr(v)
		}
	}
	switch flag {
	case "/s", "-s":
		return fullScreen, 0
	case "/c", "-c":
		return configure, h
	case "/p", "-p":
		if h != 0 {
			return preview, h
		}
	case "--autostart":
		return login, 0
	}
	return invalid, 0
}

// Windows accepts a 32-bit top-down DIB for both StretchDIBits and BMP files.
type dib struct {
	w, h    int
	data    []byte
	missing artRequest
}

func makeDIB(src image.Image) *dib {
	b := src.Bounds()
	p := image.NewRGBA(image.Rect(0, 0, b.Dx(), b.Dy()))
	draw.Draw(p, p.Bounds(), src, b.Min, draw.Src)
	for i := 0; i < len(p.Pix); i += 4 {
		p.Pix[i], p.Pix[i+2] = p.Pix[i+2], p.Pix[i]
	}
	return &dib{w: p.Rect.Dx(), h: p.Rect.Dy(), data: p.Pix}
}

func (d *dib) info() [40]byte {
	var info [40]byte
	le := binary.LittleEndian
	le.PutUint32(info[0:], 40)
	le.PutUint32(info[4:], uint32(d.w))
	le.PutUint32(info[8:], uint32(-d.h))
	le.PutUint16(info[12:], 1)
	le.PutUint16(info[14:], 32)
	le.PutUint32(info[20:], uint32(len(d.data)))
	return info
}
func (d *dib) bmp(w io.Writer) error {
	if d == nil || d.w < 1 || d.h < 1 || len(d.data) != 4*d.w*d.h {
		return errors.New("图片为空或尺寸不符")
	}
	var header [54]byte
	copy(header[:2], "BM")
	binary.LittleEndian.PutUint32(header[2:], 54+uint32(len(d.data)))
	binary.LittleEndian.PutUint32(header[10:], 54)
	info := d.info()
	copy(header[14:], info[:])
	if _, err := w.Write(header[:]); err != nil {
		return err
	}
	_, err := w.Write(d.data)
	return err
}
func saveAtomic(path string, write func(io.Writer) error) error {
	f, err := os.CreateTemp(filepath.Dir(path), ".leaf-*.tmp")
	if err != nil {
		return err
	}
	tmp := f.Name()
	defer os.Remove(tmp)
	err = write(f)
	if e := f.Close(); err == nil {
		err = e
	}
	if err != nil {
		return err
	}
	return os.Rename(tmp, path)
}

type settings struct {
	Theme            string     `json:"theme"`
	Daily            bool       `json:"daily"`
	Original         string     `json:"original,omitempty"`
	LastFile         string     `json:"lastFile,omitempty"`
	LastDay          string     `json:"lastDay,omitempty"`
	Pending          bool       `json:"pending,omitempty"`
	OriginalPosition *uint32    `json:"originalPosition,omitempty"`
	Waiting          artRequest `json:"waiting,omitempty"`
}
type desktop struct {
	settings
	settingsErr error
	dir         string
	get         func() (string, error)
	set         func(string) error
	position    func() (uint32, error)
	setPosition func(uint32) error
	displaySize func() image.Point
}

func (d *desktop) load() (err error) {
	defer func() {
		d.settingsErr = err
		if err != nil {
			// Never activate stale settings or replace an unreadable file.
			d.settings = settings{Theme: choiceMao}
		}
	}()
	data, err := os.ReadFile(filepath.Join(d.dir, "settings.json"))
	if os.IsNotExist(err) {
		d.settings = settings{Theme: choiceMao}
		return nil
	}
	if err != nil {
		return err
	}
	var state settings
	if err := json.Unmarshal(data, &state); err != nil {
		return fmt.Errorf("无法读取设置，未启用自动换页。%w", err)
	}
	state.Theme = knownTheme(state.Theme)
	d.settings = state
	return nil
}
func (d *desktop) save(s settings) error {
	if d.settingsErr != nil {
		return d.settingsErr
	}
	s.Theme = knownTheme(s.Theme)
	if err := os.MkdirAll(d.dir, 0700); err != nil {
		return err
	}
	err := saveAtomic(filepath.Join(d.dir, "settings.json"), func(w io.Writer) error { return json.NewEncoder(w).Encode(s) })
	if err == nil {
		d.settings = s
	}
	return err
}

// Both executables use the same user's settings. The saver never writes them.
func savedTheme(dir, fallback string) string {
	reader := desktop{dir: dir}
	if dir == "" || reader.load() != nil {
		return knownTheme(fallback)
	}
	return reader.Theme
}

// Render first. Do not commit a theme whose artwork could not be loaded.
// Preview browsing and today's automatic wallpaper are independent dates.
// A non-nil page means the preference changed, even if Windows subsequently
// refused the desktop update. Clearing LastDay keeps that failure retryable.
func (d *desktop) changeTheme(theme string, preview, now time.Time, render func(time.Time, string) (*dib, error)) (*dib, error) {
	if knownTheme(theme) != theme {
		return nil, errors.New("无法识别画历主题")
	}
	if knownTheme(d.Theme) == theme {
		return nil, nil
	}
	frame, err := render(preview, theme)
	if err != nil {
		return nil, err
	}
	if d.settingsErr != nil {
		d.Theme = theme // Preview only. Do not write settings or a wallpaper.
		return frame, nil
	}
	current := frame
	if d.Daily && preview.Format(time.DateOnly) != now.Format(time.DateOnly) {
		current, err = render(now, theme)
		if err != nil {
			return nil, err
		}
	}
	s := d.settings
	s.Theme = theme
	s.LastDay = ""
	s.Pending = false
	s.Waiting = artRequest{}
	if err := d.save(s); err != nil {
		return nil, err
	}
	check := desktop{dir: d.dir}
	if err := check.load(); err != nil || check.Theme != theme {
		return frame, errors.New("无法确认已保存的主题，请检查当前用户的画历设置")
	}
	if s.Daily {
		return frame, d.apply(now, current, true)
	}
	return frame, nil
}
func samePath(a, b string) bool {
	return a != "" && b != "" && strings.EqualFold(filepath.Clean(a), filepath.Clean(b))
}
func (d *desktop) slot(n int) string { return filepath.Join(d.dir, fmt.Sprintf("Calendar-%d.bmp", n)) }
func (d *desktop) owned(path string) bool {
	return samePath(d.slot(0), path) || samePath(d.slot(1), path)
}
func restorable(path string) bool {
	if !filepath.IsAbs(path) {
		return false
	}
	switch strings.ToLower(filepath.Ext(path)) {
	case ".bmp", ".jpg", ".jpeg", ".png":
		info, err := os.Stat(path)
		return err == nil && info.Mode().IsRegular() && info.Size() > 0
	}
	return false
}

var pendingWallpaper = errors.New("Windows 尚未确认墙纸，请检查系统的桌面背景设置")

func (d *desktop) verifyWallpaper(path string) error {
	got, err := d.get()
	if err != nil || !samePath(got, path) {
		return pendingWallpaper
	}
	return nil
}
func (d *desktop) setAndCheck(path string) error {
	if err := d.set(path); err != nil {
		return err
	}
	return d.verifyWallpaper(path)
}
func (d *desktop) apply(day time.Time, page *dib, enable bool) error {
	old, err := d.get()
	if err != nil {
		return err
	}
	s := d.settings
	if !d.owned(old) && !s.Pending && !strings.HasPrefix(strings.ToLower(filepath.Base(old)), "transcoded") {
		s.Original = ""
		s.OriginalPosition = nil
		if restorable(old) {
			s.Original = old
		}
	}
	if d.position != nil && s.OriginalPosition == nil {
		if pos, readErr := d.position(); readErr == nil && pos <= 5 {
			s.OriginalPosition = &pos
		}
	}
	// Keep the original path before switching. Alternate files to avoid the OS wallpaper cache.
	if err := d.save(s); err != nil {
		return err
	}
	path := d.slot(0)
	if samePath(old, path) || (!d.owned(old) && samePath(s.LastFile, path)) {
		path = d.slot(1)
	}
	if d.displaySize != nil && page != nil {
		s.Waiting = page.missing
		page = page.forDesktop(d.displaySize())
	} else if page != nil {
		s.Waiting = page.missing
	}
	if err := saveAtomic(path, page.bmp); err != nil {
		return err
	}
	err = d.setAndCheck(path)
	if err != nil && !errors.Is(err, pendingWallpaper) {
		return err
	}
	// A successful OS request can take time to become visible. Record this
	// separately so the timer only reads back, never rewrites a pending wallpaper.
	s.Pending = err != nil
	s.LastFile = path
	s.LastDay = day.Format(time.DateOnly)
	s.Daily = enable
	if saveErr := d.save(s); saveErr != nil {
		return saveErr
	}
	if s.OriginalPosition != nil && d.setPosition != nil {
		if fitErr := d.setPosition(3); fitErr != nil {
			return fitErr
		} // DWPOS_FIT protects the date from cropping.
	}
	return err
}
func (d *desktop) pause() error {
	s := d.settings
	s.Daily = false
	s.Waiting = artRequest{}
	return d.save(s)
}

// Manual selections are tied to the local day on which the user set them,
// even if the picture depicts another date. Re-check both before replacing
// a fallback. Never override an unrelated wallpaper changed in Settings.
func (d *desktop) wantedArt(day time.Time) artRequest {
	if d.Pending || d.LastDay != day.Format(time.DateOnly) || d.Theme != d.Waiting.Theme || !d.Waiting.valid() {
		return artRequest{}
	}
	return d.Waiting
}
func (d *desktop) promote(day time.Time, result *artResult) error {
	if result == nil || result.err != nil || result.page == nil || result.key.Art == "" || result.key != d.wantedArt(day) {
		return nil
	}
	current, err := d.get()
	if err != nil {
		return err
	}
	if !d.owned(current) || !samePath(current, d.LastFile) {
		s := d.settings
		s.Waiting = artRequest{}
		return d.save(s)
	}
	return d.apply(day, result.page, d.Daily)
}
func (d *desktop) restore() error {
	if err := d.pause(); err != nil {
		return err
	}
	current, err := d.get()
	if err != nil {
		return err
	}
	if !d.owned(current) || !restorable(d.Original) {
		return errors.New("当前桌面已更换或原图已不可用，请在系统个性化设置中选择背景")
	}
	if err := d.setAndCheck(d.Original); err != nil {
		return err
	}
	if d.OriginalPosition != nil && d.setPosition != nil && *d.OriginalPosition <= 5 {
		if err := d.setPosition(*d.OriginalPosition); err != nil {
			return err
		}
	}
	return d.save(settings{Theme: d.Theme})
}
