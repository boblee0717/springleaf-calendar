//go:build windows

package main

import (
	"bytes"
	"testing"
	"time"
	"unsafe"
)

// Fail at cross-compile time if Win32 receives a truncated buffer.
// WNDCLASSW and PAINTSTRUCT differ between x86 and x64/ARM64.
const saverWord = unsafe.Sizeof(uintptr(0))

var _ [8 + 8*saverWord]byte = [unsafe.Sizeof(saverClass{})]byte{}

// Go 1.20's vet uses the unpadded size of the last field. Check both
// the final buffer offset and the array stride, including x64 tail padding.
const paintStride = unsafe.Sizeof([2]saverPaint{}) - unsafe.Sizeof(saverPaint{})

var _ [28 + saverWord]byte = [unsafe.Offsetof(saverPaint{}.reserved)]byte{}
var _ [56 + 2*saverWord]byte = [paintStride]byte{}
var _ [16 + 4*saverWord]byte = [unsafe.Sizeof(saverMsg{})]byte{}

func TestAutomaticSaverDate(t *testing.T) {
	pref := desktop{dir: t.TempDir()}
	if err := pref.save(settings{Theme: choiceMao}); err != nil {
		t.Fatal(err)
	}
	// No window, network, system clock changes or real settings are needed.
	g := &gallery{}
	s := saverView{settingsPath: pref.dir, loader: artLoader{library: g}}
	defer s.loader.close()
	base := time.Date(2026, 12, 31, 12, 0, 0, 0, time.Local)
	if err := s.page(base, choiceMao); err != nil {
		t.Fatal(err)
	}
	// A late download for yesterday must never be applied after midnight.
	s.loader.done = make(chan artResult, 1)
	s.loader.stop = func() {}
	s.loader.done <- artResult{key: s.frame.missing, page: s.frame}
	check := func(day time.Time, theme string, now time.Time) {
		t.Helper()
		if !s.refresh(day, now) || s.date != day.Format(time.DateOnly) || s.theme != theme {
			t.Fatal("stale saver after clock or theme change", s.date, s.theme)
		}
		frame, err := g.localFrame(day, theme)
		if err != nil || len(s.frame.data) == 0 || !bytes.Equal(frame.data, s.frame.data) {
			t.Fatal("wrong saver image", err)
		}
		if s.refresh(day, now) {
			t.Fatal("unnecessary immediate repaint")
		}
	}
	check(base.AddDate(0, 0, 1), choiceMao, base)
	next := base.AddDate(0, 0, 40)
	check(next, choiceMao, base.Add(time.Second))
	if err := pref.save(settings{Theme: choiceJay}); err != nil {
		t.Fatal(err)
	}
	check(next, choiceJay, base.Add(4*time.Second))
	check(base, choiceJay, base.Add(5*time.Second))
}
