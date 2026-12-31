package main

import (
	"bytes"
	"encoding/binary"
	"errors"
	"image"
	"image/color"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestArticleURLs(t *testing.T) {
	for s, valid := range map[string]bool{
		"https://example.org/出处#page=1": true, "http://example.org/article/": true,
		"file:///C:/path": false, "about:blank": false, "https:": false, "https://u:p@example.com": false, "": false,
	} {
		if validArticle(s) != valid {
			t.Errorf("invalid decision for %q", s)
		}
	}
}

func TestModes(t *testing.T) {
	for _, tt := range []struct {
		exe   string
		args  []string
		want  runMode
		owner uintptr
	}{
		{"画历.EXE", nil, interactive, 0}, {"画历.scr", nil, configure, 0},
		{"画历.exe", []string{"--autostart"}, login, 0},
		{"画历.exe", []string{"/s"}, fullScreen, 0},
		{"画历.scr", []string{"/S"}, fullScreen, 0},
		{"画历.scr", []string{"-p", "123"}, preview, 123},
		{"画历.scr", []string{"/P:0x102A"}, preview, 4138},
		{"画历.scr", []string{"/p", "0"}, invalid, 0},
		{"画历.scr", []string{"/p", "-1"}, invalid, 0},
		{"画历.scr", []string{"/p"}, invalid, 0},
		{"画历.scr", []string{"/c:444"}, configure, 444},
		{"画历.scr", []string{"/C"}, configure, 0},
		{"画历.scr", []string{"/wrong"}, invalid, 0},
	} {
		mode, hwnd := parseMode(tt.exe, tt.args)
		if mode != tt.want || hwnd != tt.owner {
			t.Errorf("parse %v: got %v, %v", tt, mode, hwnd)
		}
	}
}
func testDIB() *dib {
	r := image.Rect(-1, 3, 2, 5)
	src := image.NewRGBA(r)
	src.Set(-1, 3, color.RGBA{0x11, 0x22, 0x33, 0xff})
	src.Set(1, 4, color.RGBA{0xaa, 0xbb, 0xcc, 0xff})
	return makeDIB(src)
}
func TestBitmap(t *testing.T) {
	var output bytes.Buffer
	d := testDIB()
	if err := d.bmp(&output); err != nil {
		t.Fatal(err)
	}
	data := output.Bytes()
	le := binary.LittleEndian
	if len(data) != 54+3*2*4 || string(data[:2]) != "BM" || le.Uint32(data[2:]) != uint32(len(data)) || le.Uint32(data[10:]) != 54 || le.Uint32(data[14:]) != 40 || le.Uint32(data[18:]) != 3 || int32(le.Uint32(data[22:])) != -2 || le.Uint16(data[28:]) != 32 || le.Uint32(data[34:]) != 24 {
		t.Fatal("incorrect BMP header")
	}
	if !bytes.Equal(data[54:58], []byte{0x33, 0x22, 0x11, 0xff}) ||
		!bytes.Equal(data[len(data)-4:], []byte{0xcc, 0xbb, 0xaa, 0xff}) {
		t.Fatal("incorrect channel or row ordering")
	}
}
func TestDesktop(t *testing.T) {
	root := t.TempDir()
	original := filepath.Join(root, "旧 画历.jpg")
	if err := os.WriteFile(original, []byte("original"), 0600); err != nil {
		t.Fatal(err)
	}
	current, writes := original, 0
	mode := uint32(4)
	d := desktop{dir: filepath.Join(root, "SpringLeaf"),
		get:         func() (string, error) { return current, nil },
		position:    func() (uint32, error) { return mode, nil },
		setPosition: func(p uint32) error { mode = p; return nil },
		set:         func(path string) error { current = path; writes++; return nil }}
	if err := d.load(); err != nil || d.Daily || writes != 0 {
		t.Fatal("unexpected first launch state")
	}
	image := testDIB()
	start := time.Date(2026, 12, 31, 12, 0, 0, 0, time.UTC)
	for i := 0; i < 366; i++ {
		day := start.AddDate(0, 0, i)
		old := current
		if err := d.apply(day, image, true); err != nil {
			t.Fatal(err)
		}
		if current == old || !d.owned(current) || !d.Daily || d.Original != original || d.LastDay != day.Format(time.DateOnly) || mode != 3 {
			t.Fatal("wrong state after apply")
		}
	}
	pics, _ := filepath.Glob(filepath.Join(d.dir, "*.bmp"))
	if writes != 366 || len(pics) != 2 {
		t.Fatal("cache or invocation count")
	}
	d.settings = settings{}
	if err := d.load(); err != nil || !d.Daily || d.Original != original || current != d.LastFile {
		t.Fatal("state not recovered")
	}
	if err := d.pause(); err != nil || d.Daily || current != d.LastFile {
		t.Fatal("pause should keep current wallpaper")
	}
	if err := d.restore(); err != nil || d.Daily || current != original || d.Original != "" || mode != 4 {
		t.Fatal("failed to restore")
	}
	data, err := os.ReadFile(original)
	if err != nil || string(data) != "original" {
		t.Fatal("original modified")
	}
}
func TestDesktopFailures(t *testing.T) {
	root := t.TempDir()
	current := filepath.Join(root, "base.png")
	if err := os.WriteFile(current, []byte("base"), 0600); err != nil {
		t.Fatal(err)
	}
	d := desktop{dir: filepath.Join(root, "data"),
		get: func() (string, error) { return current, nil }, set: func(string) error { return nil }}
	now, page := time.Now(), testDIB()
	if err := d.apply(now, page, true); !errors.Is(err, pendingWallpaper) || !d.Daily || !d.Pending || d.LastDay != now.Format(time.DateOnly) {
		t.Fatal("readback accepted wrong wallpaper")
	}
	if err := d.save(settings{}); err != nil {
		t.Fatal(err)
	}
	d.set = func(string) error { return errors.New("policy") }
	if err := d.apply(now, page, true); err == nil || d.Daily || d.LastDay != "" {
		t.Fatal("ignored set failure")
	}
	d.set = func(path string) error { current = path; return nil }
	if err := d.apply(now, page, true); err != nil {
		t.Fatal(err)
	}
	current = "changed-manually"
	if err := d.restore(); err == nil || current != "changed-manually" || d.Daily {
		t.Fatal("overrode an unrelated image")
	}
	if err := os.WriteFile(filepath.Join(d.dir, "settings.json"), []byte(`{"daily":true,`), 0600); err != nil {
		t.Fatal(err)
	}
	if err := d.load(); err == nil || d.Daily {
		t.Fatal("bad JSON enabled daily updates")
	}
}

func TestDamagedSettingsAllowReadOnlyPreview(t *testing.T) {
	d := desktop{dir: t.TempDir(), settings: settings{Theme: choiceJay, Daily: true}}
	path := filepath.Join(d.dir, "settings.json")
	damaged := []byte(`{"daily":true,"theme":"jay",`)
	if err := os.WriteFile(path, damaged, 0600); err != nil {
		t.Fatal(err)
	}
	if err := d.load(); err == nil || d.settingsErr == nil || d.Theme != choiceMao || d.Daily {
		t.Fatal("damaged settings did not disable automatic writes")
	}
	now := time.Date(2027, 1, 2, 12, 0, 0, 0, time.UTC)
	if frame, err := d.changeTheme(choiceJay, now, now, themeProbe); err != nil || frame == nil || d.Theme != choiceJay || d.Daily {
		t.Fatal("read-only preview unavailable", err)
	}
	if err := d.save(settings{Daily: true}); err == nil {
		t.Fatal("unexpected settings write")
	}
	if got, err := os.ReadFile(path); err != nil || !bytes.Equal(got, damaged) {
		t.Fatal("damaged settings overwritten", err)
	}
	if err := os.WriteFile(path, []byte(`{"theme":"mao"}`), 0600); err != nil {
		t.Fatal(err)
	}
	if err := d.load(); err != nil || d.settingsErr != nil || d.Theme != choiceMao {
		t.Fatal("could not reload repaired settings", err)
	}
}
