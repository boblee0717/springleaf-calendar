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

	// The first user action after midnight may precede the 10 s timer.
	// Commit the selected theme only once, with the new day's picture.
	now := today()
	a.now = now.AddDate(0, 0, -1)
	if err := a.browse(a.now, true); err != nil {
		t.Fatal(err)
	}
	if err := a.command(idMao); err != nil {
		t.Fatal(err)
	}
	assertPage(now)
	if a.Theme != choiceMao || !a.now.Equal(now) || a.LastDay != now.Format(dayFormat) || writes != 3 {
		t.Fatalf("theme change at midnight: theme=%s now=%v day=%s writes=%d", a.Theme, a.now, a.LastDay, writes)
	}
	next := func() {
		t.Helper()
		if err := a.command(idNext); err != nil {
			t.Fatal(err)
		}
	}
	next()
	// Explicit same-day browsing survives timer ticks and routine power
	// notifications, including when changing theme.
	if err := a.command(idJay); err != nil {
		t.Fatal(err)
	}
	a.proc(a.hwnd, 0x0113, 1, 0)
	a.proc(a.hwnd, 0x0218, 10, 0) // battery status change
	assertPage(now.AddDate(0, 0, 1))
	a.proc(a.hwnd, 0x0218, 18, 0) // automatic resume
	assertPage(now)
	next()
	a.proc(a.hwnd, 0x001e, 0, 0) // time or timezone changed
	assertPage(now)
	next()
	a.proc(a.hwnd, 0x0005, 1, 0) // minimize
	a.proc(a.hwnd, 0x0005, 0, 0) // restore
	assertPage(now)
	next()
	a.busy = true
	a.proc(a.hwnd, 0x0218, 7, 0) // resume during a modal operation
	a.busy = false
	a.proc(a.hwnd, 0x0113, 2, 0)
	assertPage(now)
	if writes != 4 {
		t.Fatalf("resume, restore or clock events duplicated daily writes: %d", writes)
	}
	// A missing date label must not disable timers or keyboard navigation.
	delete(a.controls, idDate)
	next()
	a.proc(a.hwnd, 0x0218, 6, 0)
	var caption [80]uint16
	user.NewProc("GetWindowTextW").Call(a.hwnd, uintptr(unsafe.Pointer(&caption[0])), uintptr(len(caption)))
	if got := syscall.UTF16ToString(caption[:]); got != title+" · "+now.Format(dayFormat) || !a.day.Equal(now) || writes != 4 {
		t.Fatalf("missing date label: title=%s day=%v writes=%d", got, a.day, writes)
	}
	t.Log("PASS theme change at midnight, power events, time change, restore and missing date label")
	t.Log("PASS read-only date label, both themes, Dec 31 -> Jan 1, multi-day wake, Feb 1, leap day and Today")
}
