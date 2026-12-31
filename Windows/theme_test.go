package main

import (
	"errors"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func themeProbe(day time.Time, theme string) (*dib, error) {
	kind := byte(1)
	if theme == choiceJay {
		kind = 2
	}
	return &dib{w: 1, h: 1, data: []byte{kind, byte(day.Day()), byte(day.Month()), 255}}, nil
}

func TestThemePreferenceNoDesktop(t *testing.T) {
	dir := t.TempDir()
	d := desktop{dir: dir} // No desktop APIs. A preview-only change must not touch them.
	if err := d.load(); err != nil || d.Theme != choiceMao || savedTheme(dir, choiceMao) != choiceMao {
		t.Fatal("missing default theme")
	}
	now := time.Date(2027, 2, 1, 12, 0, 0, 0, time.UTC)
	preview := now.AddDate(0, 0, 4)
	frame, err := d.changeTheme(choiceJay, preview, now, themeProbe)
	if err != nil || frame == nil || frame.data[0] != 2 || frame.data[1] != 5 || d.Daily || d.LastFile != "" {
		t.Fatal("preview-only switch failed", err)
	}
	if savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("saver cannot see theme")
	}
	next := desktop{dir: dir}
	if err := next.load(); err != nil || next.Theme != choiceJay {
		t.Fatal("theme changed after restart")
	}
	if err := next.pause(); err != nil || savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("pause lost theme")
	}
	if _, err := next.changeTheme("oops", preview, now, themeProbe); err == nil || savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("unknown theme accepted")
	}
	if _, err := next.changeTheme(choiceMao, preview, now, themeProbe); err != nil || savedTheme(dir, choiceJay) != choiceMao {
		t.Fatal("switch back failed")
	}
	entries, err := os.ReadDir(dir)
	if err != nil || len(entries) != 1 || entries[0].Name() != "settings.json" {
		t.Fatal("unexpected wallpaper export while disabled")
	}
}

func TestThemeSwitchUsesToday(t *testing.T) {
	dir := t.TempDir()
	current := filepath.Join(dir, "original.jpg")
	if err := os.WriteFile(current, []byte("static"), 0600); err != nil {
		t.Fatal(err)
	}
	writes := 0
	d := desktop{dir: dir, get: func() (string, error) { return current, nil }, set: func(path string) error { current = path; writes++; return nil }}
	now := time.Date(2027, 12, 31, 12, 0, 0, 0, time.UTC)
	initial, _ := themeProbe(now, choiceMao)
	if err := d.apply(now, initial, true); err != nil {
		t.Fatal(err)
	}
	preview := now.AddDate(0, 0, 1)
	frame, err := d.changeTheme(choiceJay, preview, now, themeProbe)
	if err != nil || frame == nil || frame.data[0] != 2 || frame.data[1] != 1 || frame.data[2] != 1 {
		t.Fatal("incorrect preview", err)
	}
	actual, err := os.ReadFile(current)
	if err != nil || len(actual) != 58 || actual[54] != 2 || actual[55] != 31 || actual[56] != 12 || writes != 2 {
		t.Fatal("wallpaper did not use today's new theme", err)
	}
	if d.LastDay != "2027-12-31" || !d.Daily || d.Theme != choiceJay || savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("theme and desktop desynchronized")
	}
	if _, err := d.changeTheme(choiceJay, now, now, themeProbe); err != nil || writes != 2 {
		t.Fatal("duplicate write")
	}
	if err := d.restore(); err != nil || d.Daily || savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("restoring wallpaper lost chosen theme", err)
	}
}

func TestThemeLegacyAndFailures(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "settings.json")
	if err := os.WriteFile(path, []byte(`{"daily":true,"lastDay":"2027-06-02"}`), 0600); err != nil {
		t.Fatal(err)
	}
	d := desktop{dir: dir, get: func() (string, error) { return "", nil }, set: func(string) error { return errors.New("policy") }}
	if err := d.load(); err != nil || d.Theme != choiceMao || !d.Daily {
		t.Fatal("legacy settings broken")
	}
	now := time.Date(2027, 6, 2, 12, 0, 0, 0, time.UTC)
	broken := func(at time.Time, theme string) (*dib, error) {
		if at.Equal(now) {
			return nil, errors.New("render failed")
		}
		return themeProbe(at, theme)
	}
	if page, err := d.changeTheme(choiceJay, now.AddDate(0, 0, 1), now, broken); err == nil || page != nil || savedTheme(dir, choiceMao) != choiceMao {
		t.Fatal("failed render committed theme")
	}
	if page, err := d.changeTheme(choiceJay, now, now, themeProbe); err == nil || page == nil || d.LastDay != "" || !d.Daily || savedTheme(dir, choiceMao) != choiceJay {
		t.Fatal("failed wallpaper must remain retryable")
	}
	if err := os.WriteFile(path, []byte(`{"theme":`), 0600); err != nil {
		t.Fatal(err)
	}
	if savedTheme(dir, choiceJay) != choiceJay {
		t.Fatal("unreadable setting should keep last good screen saver page")
	}
	if themeName(choiceMao) != "毛泽东语录" || themeName(choiceJay) != "周杰伦" || sourceLabel(choiceJay) != "歌曲信息" || sourceLabel(choiceMao) != "语录出处" {
		t.Fatal("theme labels")
	}
}
