//go:build windows

package main

import (
	"bytes"
	"fmt"
	"runtime"
	"syscall"
	"testing"
	"time"
	"unsafe"
)

// Exercise the production window constructor and date rendering on Windows.
// No notification-area icon, real wallpaper, startup setting or update check.
func TestAutomaticDateWindow(t *testing.T) {
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	g, err := offlineGallery()
	if err != nil {
		t.Fatal(err)
	}
	a := &application{controls: make(map[int]uintptr), scale: 96}
	a.Theme = choiceMao
	a.dir = t.TempDir()
	a.loader.library = g
	defer a.loader.close()
	class := wide(fmt.Sprintf("SpringLeaf.DateTest.%d", time.Now().UnixNano()))
	if err := a.createMainWindow(class); err != nil {
		t.Fatal(err)
	}
	defer user.NewProc("UnregisterClassW").Call(uintptr(unsafe.Pointer(class)), a.instance)
	defer user.NewProc("DestroyWindow").Call(a.hwnd)
	dateLabel := a.controls[idDate]
	var kind [32]uint16
	user.NewProc("GetClassNameW").Call(dateLabel, uintptr(unsafe.Pointer(&kind[0])), uintptr(len(kind)))
	if got := syscall.UTF16ToString(kind[:]); got != "Static" && got != "STATIC" {
		t.Fatalf("unexpected date class: %q", got)
	}
	assertPage := func(day time.Time) {
		t.Helper()
		var buf [80]uint16
		user.NewProc("GetWindowTextW").Call(dateLabel, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
		if got := syscall.UTF16ToString(buf[:]); got != day.Format("2006 年 01 月 02 日") || !a.day.Equal(day) {
			t.Fatalf("label=%q date=%v expected=%v", got, a.day, day)
		}
		frame, e := g.localFrame(day, a.Theme)
		if e != nil || a.page == nil || len(a.page.data) == 0 || !bytes.Equal(a.page.data, frame.data) {
			t.Fatal("wrong rendered page", e)
		}
	}
	assertPage(today())
	if len(a.controls) != len(widgets) {
		t.Fatal("incomplete main window")
	}
	t.Log("Startup read the local clock and rendered", a.day.Format(dayFormat))
	base := time.Date(2026, 12, 31, 12, 0, 0, 0, time.Local)
	for _, theme := range []string{choiceMao, choiceJay} {
		a.Theme = theme
		a.now = base
		if err = a.browse(base.AddDate(0, 0, -4), true); err != nil {
			t.Fatal(err)
		}
		// A preview stays put until the local date actually changes.
		a.updateAt(base)
		assertPage(base.AddDate(0, 0, -4))
		for _, next := range []time.Time{base.AddDate(0, 0, 1), base.AddDate(0, 0, 15), base.AddDate(0, 0, 32), time.Date(2028, 2, 29, 12, 0, 0, 0, time.Local)} {
			a.updateAt(next)
			assertPage(next)
		}
		a.updateClock()
		assertPage(today())
		if err = a.command(idNext); err != nil {
			t.Fatal(err)
		}
		assertPage(today().AddDate(0, 0, 1))
		if err = a.command(idToday); err != nil {
			t.Fatal(err)
		}
		assertPage(today())
	}
	// Day changes also apply the correct wallpaper without any keyboard
	// input. A repeat timer tick on the same day must not write again.
	current, writes := "", 0
	a.get = func() (string, error) { return current, nil }
	a.set = func(file string) error { current = file; writes++; return nil }
	a.Daily = true
	a.now = base
	for i, day := range []time.Time{base.AddDate(0, 0, 1), base.AddDate(0, 0, 10)} {
		a.updateAt(day)
		a.updateAt(day)
		assertPage(day)
		if writes != i+1 || a.LastDay != day.Format(dayFormat) || !a.owned(current) {
			t.Fatalf("unexpected daily update: writes=%d, day=%s, path=%s", writes, a.LastDay, current)
		}
	}
	t.Log("PASS simulated automatic wallpaper across midnight and wake, no same-day rewrite")
	t.Log("PASS read-only date label, both themes, Dec 31 -> Jan 1, multi-day wake, Feb 1, leap day and Today")
}
