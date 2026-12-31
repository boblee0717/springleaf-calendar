package main

import (
	"bytes"
	"crypto/sha256"
	"errors"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestUpdateSelection(t *testing.T) {
	for _, tt := range []struct {
		arch         string
		legacy       bool
		major, minor uint32
		want         string
	}{
		{"amd64", false, 10, 0, "windows-x64"}, {"386", false, 10, 0, "windows-x86"}, {"arm64", false, 10, 0, "windows-arm64"},
		{"amd64", true, 6, 1, "win7-x64"}, {"386", true, 6, 1, "win7-x86"}, {"amd64", true, 10, 0, "win7-x64"},
		{"arm64", true, 6, 1, ""}, {"amd64", false, 6, 1, ""}, {"arm64", false, 6, 3, ""}, {"386", true, 6, 0, ""}, {"arm", false, 10, 0, ""},
	} {
		if got := updatePlatform(tt.arch, tt.legacy, tt.major, tt.minor); got != tt.want {
			t.Errorf("%+v got %q", tt, got)
		}
	}
}

func TestUpdateReminderIsNotAnInstaller(t *testing.T) {
	dir := t.TempDir()
	now := time.Date(2027, 1, 1, 12, 0, 0, 0, time.Local)
	reminder := updateReminder{now.Format(time.DateOnly), "2.4.0"}
	if e := reminder.persist(dir); e != nil {
		t.Fatal(e)
	}
	if r := loadReminder(dir, now); r != reminder {
		t.Fatal(r)
	}
	if r := loadReminder(dir, now.AddDate(0, 0, 1)); r.Day != "" {
		t.Fatal("daily check suppressed")
	}
	reminder.Latest = "https://example.invalid/update"
	if e := reminder.persist(dir); e != nil {
		t.Fatal(e)
	}
	if r := loadReminder(dir, now); r.Latest != "" {
		t.Fatal("untrusted link accepted")
	}
}

func TestUpdateReplacementAndRollback(t *testing.T) {
	old, newer, other := []byte("local v1 fixture"), []byte("latest v2 fixture"), []byte("not an application")
	for _, mode := range []string{"normal", "unrelated-saver", "moved-app", "locked-app", "locked-saver", "restart-failure", "backup-symlink"} {
		t.Run(mode, func(t *testing.T) {
			dir := t.TempDir()
			exe := filepath.Join(dir, "朝夕画历.exe")
			scr := filepath.Join(dir, "朝夕画历.scr")
			prefs := filepath.Join(dir, "settings.json")
			for _, path := range []string{exe, scr, prefs} {
				if e := os.WriteFile(path, old, 0600); e != nil {
					t.Fatal(e)
				}
			}
			if mode == "moved-app" {
				if e := os.WriteFile(exe, other, 0600); e != nil {
					t.Fatal(e)
				}
			}
			if mode == "unrelated-saver" {
				if e := os.WriteFile(scr, other, 0600); e != nil {
					t.Fatal(e)
				}
			}
			if mode == "backup-symlink" {
				if e := os.Remove(scr); e != nil {
					t.Fatal(e)
				}
				if e := os.Symlink(prefs, scr); e != nil {
					t.Skip(e)
				}
			}
			move := func(src, dest string) error {
				if _, err := os.Lstat(dest); !os.IsNotExist(err) {
					return errors.New("unexpected overwrite")
				}
				if (mode == "locked-app" && src == exe) || (mode == "locked-saver" && dest == scr && filepath.Base(src) == "candidate.bin") {
					return errors.New("locked")
				}
				return os.Rename(src, dest)
			}
			launches := 0
			restart := func() error {
				launches++
				// No executable is ever started. Verify both files at the
				// handover boundary and simulate a launcher failure.
				b, e := os.ReadFile(exe)
				if e != nil || !bytes.Equal(b, newer) {
					t.Fatal("premature restart")
				}
				if mode == "restart-failure" {
					return errors.New("new app did not start")
				}
				return nil
			}
			e := replaceApplication(exe, scr, sha256.Sum256(old), newer, move, restart)
			success := mode == "normal" || mode == "unrelated-saver" || mode == "backup-symlink"
			if success != (e == nil) {
				t.Fatalf("result %v", e)
			}
			if want := success || mode == "restart-failure"; (launches == 1) != want {
				t.Fatal("unexpected launch count", launches)
			}
			check := func(path string, expected []byte) {
				actual, err := os.ReadFile(path)
				if err != nil || !bytes.Equal(actual, expected) {
					t.Fatal("wrong final file", path, err, string(actual))
				}
			}
			expectedApp, expectedSaver := old, old
			if success {
				expectedApp, expectedSaver = newer, newer
			}
			if mode == "moved-app" {
				expectedApp = other
			}
			if mode == "unrelated-saver" {
				expectedSaver = other
			}
			if mode == "backup-symlink" {
				expectedSaver = old
			}
			check(exe, expectedApp)
			check(scr, expectedSaver)
			check(prefs, old)
			if entries, e := os.ReadDir(dir); e != nil || len(entries) != 3 {
				t.Fatal("unexpected staged files", entries, e)
			}
		})
	}
}
