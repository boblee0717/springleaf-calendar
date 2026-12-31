//go:build windows

package main

import (
	"fmt"
	"image"
	"path/filepath"
	"syscall"
	"time"
	"unsafe"
)

// The caller has locked this goroutine to a Windows thread. The .scr owns this
// message loop. A non-zero parent means the small preview in Control Panel.
func runSaver(parent uintptr) error {
	dir, _ := settingsDir()
	cache := ""
	if dir != "" {
		cache = filepath.Join(dir, "art")
	}
	s := &saverView{parent: parent, settingsPath: dir, loader: newArtLoader(cache)}
	defer s.loader.close()
	if !s.layout() {
		return fmt.Errorf("无法取得屏保显示区域")
	}
	if err := s.page(today(), savedTheme(dir, choiceMao)); err != nil {
		return err
	}
	s.loader.poll(time.Now(), s.frame.missing)
	instance, _, _ := syscall.NewLazyDLL("kernel32.dll").NewProc("GetModuleHandleW").Call(0)
	name, _ := syscall.UTF16PtrFromString("SpringLeafScreenSaver")
	wc := saverClass{callback: syscall.NewCallback(s.proc), instance: instance, name: name}
	if atom, _, err := saverUser.NewProc("RegisterClassW").Call(uintptr(unsafe.Pointer(&wc))); atom == 0 {
		return fmt.Errorf("注册屏保窗口失败：%w", err)
	}
	defer saverUser.NewProc("UnregisterClassW").Call(uintptr(unsafe.Pointer(name)), instance)

	const (
		popup       = 0x80000000
		child       = 0x40000000
		topmostTool = 0x08 | 0x80
	)
	var style, extended uintptr = popup, topmostTool
	if parent != 0 {
		style, extended = child, 0
	}
	r := s.bounds
	hwnd, _, err := saverUser.NewProc("CreateWindowExW").Call(
		extended, uintptr(unsafe.Pointer(name)), uintptr(unsafe.Pointer(name)), style,
		uintptr(r.Min.X), uintptr(r.Min.Y), uintptr(r.Dx()), uintptr(r.Dy()),
		parent, 0, instance, 0)
	if hwnd == 0 {
		return fmt.Errorf("创建屏保窗口失败：%w", err)
	}
	if timer, _, err := saverUser.NewProc("SetTimer").Call(hwnd, 1, 1000, 0); timer == 0 {
		saverDestroy.Call(hwnd)
		return fmt.Errorf("启动屏保计时失败：%w", err)
	}
	if parent == 0 {
		s.cursorOK = saverCursor(&s.cursor)
		saverUser.NewProc("ShowWindow").Call(hwnd, 5) // SW_SHOW
		saverUser.NewProc("SetForegroundWindow").Call(hwnd)
	} else {
		saverUser.NewProc("ShowWindow").Call(hwnd, 4) // SW_SHOWNOACTIVATE
	}
	saverUser.NewProc("UpdateWindow").Call(hwnd)
	get := saverUser.NewProc("GetMessageW")
	translate := saverUser.NewProc("TranslateMessage")
	dispatch := saverUser.NewProc("DispatchMessageW")
	var msg saverMsg
	for {
		ok, _, err := get.Call(uintptr(unsafe.Pointer(&msg)), 0, 0, 0)
		switch int32(ok) {
		case -1:
			saverDestroy.Call(hwnd)
			return fmt.Errorf("读取屏保消息失败：%w", err)
		case 0:
			return nil
		}
		translate.Call(uintptr(unsafe.Pointer(&msg)))
		dispatch.Call(uintptr(unsafe.Pointer(&msg)))
	}
}

var (
	saverUser        = user
	saverDefault     = saverUser.NewProc("DefWindowProcW")
	saverInvalidate  = saverUser.NewProc("InvalidateRect")
	saverDestroy     = saverUser.NewProc("DestroyWindow")
	saverPosition    = saverUser.NewProc("GetCursorPos")
	saverClient      = saverUser.NewProc("GetClientRect")
	saverBegin       = saverUser.NewProc("BeginPaint")
	saverEnd         = saverUser.NewProc("EndPaint")
	saverFill        = saverUser.NewProc("FillRect")
	saverSaveDC      = gdi.NewProc("SaveDC")
	saverClip        = gdi.NewProc("IntersectClipRect")
	saverRestoreDC   = gdi.NewProc("RestoreDC")
	saverBlack, _, _ = gdi.NewProc("GetStockObject").Call(4) // BLACK_BRUSH
)

type saverPoint struct{ x, y int32 }
type saverRect struct{ left, top, right, bottom int32 }
type saverClass struct {
	style                              uint32
	callback                           uintptr
	classBytes, windowBytes            int32
	instance, icon, cursor, background uintptr
	menu, name                         *uint16
}
type saverMsg struct {
	hwnd     uintptr
	message  uint32
	wp, lp   uintptr
	at       uint32
	position saverPoint
	private  uint32
}
type saverPaint struct {
	dc                 uintptr
	erase              int32
	rect               saverRect
	restore, incUpdate int32
	reserved           [32]byte
}

type saverView struct {
	loader       artLoader
	parent       uintptr
	bounds       image.Rectangle
	screens      []image.Rectangle
	enumerate    uintptr
	frame        *dib
	date         string
	settingsPath string
	theme        string
	nextCheck    time.Time
	retryAt      time.Time
	offset       int
	cursor       saverPoint
	cursorOK     bool
}

func saverCursor(p *saverPoint) bool {
	ok, _, _ := saverPosition.Call(uintptr(unsafe.Pointer(p)))
	return ok != 0
}

func (s *saverView) layout() bool {
	if s.parent != 0 {
		var r saverRect
		if ok, _, _ := saverClient.Call(s.parent, uintptr(unsafe.Pointer(&r))); ok == 0 {
			return false // host has closed its preview
		}
		s.bounds = image.Rect(0, 0, max(1, int(r.right)), max(1, int(r.bottom)))
		s.screens = []image.Rectangle{s.bounds}
		return true
	}
	// One popup avoids focus switches between saver windows. Monitor rectangles
	// are virtual-screen coordinates and may have negative X and/or Y.
	if s.enumerate == 0 {
		s.enumerate = syscall.NewCallback(func(_, _ uintptr, p *saverRect, _ uintptr) uintptr {
			r := image.Rect(int(p.left), int(p.top), int(p.right), int(p.bottom))
			if !r.Empty() {
				s.screens = append(s.screens, r)
				s.bounds = s.bounds.Union(r)
			}
			return 1
		})
	}
	s.screens = s.screens[:0]
	s.bounds = image.Rectangle{}
	ok, _, _ := saverUser.NewProc("EnumDisplayMonitors").Call(0, 0, s.enumerate, 0)
	return ok != 0 && !s.bounds.Empty()
}

func (s *saverView) resize(hwnd uintptr) {
	old := s.bounds
	if !s.layout() {
		saverDestroy.Call(hwnd)
		return
	}
	if r := s.bounds; old != r {
		// Keep the existing Z-order and leave the preview host in focus.
		saverUser.NewProc("SetWindowPos").Call(hwnd, 0, uintptr(r.Min.X), uintptr(r.Min.Y),
			uintptr(r.Dx()), uintptr(r.Dy()), 0x04|0x10)
	}
	if old != s.bounds || s.parent == 0 {
		saverInvalidate.Call(hwnd, 0, 0)
	}
}

func (s *saverView) page(now time.Time, theme string) error {
	frame, err := s.loader.library.localFrame(now, theme)
	if err != nil {
		return err
	}
	s.frame = frame
	s.theme = theme
	s.date = now.Format("2006-01-02")
	return nil
}

func (s *saverView) tick(hwnd uintptr) {
	if s.parent != 0 {
		s.resize(hwnd)
	}
	if s.refresh(today(), time.Now()) {
		saverInvalidate.Call(hwnd, 0, 0)
	}
}

func (s *saverView) refresh(day, now time.Time) bool {
	dirty := false
	theme := s.theme
	if !now.Before(s.nextCheck) || s.date != day.Format(time.DateOnly) {
		theme = savedTheme(s.settingsPath, s.theme)
		s.nextCheck = now.Add(2 * time.Second)
	}
	if (s.date != day.Format(time.DateOnly) || s.theme != theme) && !now.Before(s.retryAt) {
		// Retain the last good image on a transient read failure.
		dirty = s.page(day, theme) == nil
		if dirty {
			s.retryAt = time.Time{}
		} else {
			s.retryAt = now.Add(time.Minute)
		}
	}
	if s.date == day.Format(time.DateOnly) && s.theme == theme {
		if result := s.loader.poll(now, s.frame.missing); result != nil && result.key.Theme == s.theme && result.key.Date == s.date {
			s.frame = result.page
			dirty = true
		}
	}
	if step := int(now.Unix() / 25 & 7); s.parent == 0 && step != s.offset {
		s.offset = step
		dirty = true
	}
	return dirty
}

func (s *saverView) paint(hwnd uintptr) {
	var p saverPaint
	dc, _, _ := saverBegin.Call(hwnd, uintptr(unsafe.Pointer(&p)))
	defer saverEnd.Call(hwnd, uintptr(unsafe.Pointer(&p)))
	if dc == 0 {
		return
	}
	for _, monitor := range s.screens {
		box := monitor.Sub(s.bounds.Min)
		r := saverFrame(box, s.frame, s.parent != 0, s.offset)
		if !r.In(box) {
			// One virtual window spans all monitors. Clip the overscan before
			// drawing so adjacent screens never receive a sliver of this one.
			if saved, _, _ := saverSaveDC.Call(dc); saved != 0 {
				clip, _, _ := saverClip.Call(dc, uintptr(box.Min.X), uintptr(box.Min.Y), uintptr(box.Max.X), uintptr(box.Max.Y))
				if clip != 0 {
					s.frame.draw(dc, r.Min.X, r.Min.Y, r.Dx(), r.Dy())
				}
				saverRestoreDC.Call(dc, saved)
				if clip != 0 {
					continue
				}
			}
			r = saverFrame(box, s.frame, true, 0)
		}
		// Paint only the new margins to avoid flashing black at every move.
		fill := func(x, y, right, bottom int) {
			if right <= x || bottom <= y {
				return
			}
			b := saverRect{int32(x), int32(y), int32(right), int32(bottom)}
			saverFill.Call(dc, uintptr(unsafe.Pointer(&b)), saverBlack)
		}
		fill(box.Min.X, box.Min.Y, box.Max.X, r.Min.Y)
		fill(box.Min.X, r.Max.Y, box.Max.X, box.Max.Y)
		fill(box.Min.X, r.Min.Y, r.Min.X, r.Max.Y)
		fill(r.Max.X, r.Min.Y, box.Max.X, r.Max.Y)
		s.frame.draw(dc, r.Min.X, r.Min.Y, r.Dx(), r.Dy())
	}
}

func (s *saverView) proc(hwnd, msg, wp, lp uintptr) uintptr {
	switch msg {
	case 0x0002: // WM_DESTROY
		saverUser.NewProc("PostQuitMessage").Call(0)
		return 0
	case 0x000F: // WM_PAINT
		s.paint(hwnd)
		return 0
	case 0x0014: // WM_ERASEBKGND
		return 1
	case 0x0113: // WM_TIMER
		s.tick(hwnd)
		return 0
	case 0x001E, 0x0218: // WM_TIMECHANGE, WM_POWERBROADCAST
		if msg == 0x001E || isResumeEvent(wp) {
			s.nextCheck, s.retryAt = time.Time{}, time.Time{}
			s.tick(hwnd)
		}
		return 1
	case 0x007E: // WM_DISPLAYCHANGE
		s.resize(hwnd)
		return 0
	case 0x0112: // WM_SYSCOMMAND: don't launch a nested saver
		if wp&0xfff0 == 0xf140 {
			return 0
		}
	}
	if s.parent == 0 {
		quit := false
		switch msg {
		case 0x0020: // WM_SETCURSOR
			saverUser.NewProc("SetCursor").Call(0)
			return 1
		case 0x001C: // WM_ACTIVATEAPP
			quit = wp == 0
		case 0x0100, 0x0101, 0x0104, 0x0105, // regular & system keys
			0x0201, 0x0204, 0x0207, 0x020A, 0x020B, 0x020E, 0x0246: // buttons, wheel, touch
			quit = true
		case 0x0200: // WM_MOUSEMOVE: ignore synthetic initial moves
			var p saverPoint
			if saverCursor(&p) {
				if !s.cursorOK {
					s.cursor, s.cursorOK = p, true
				}
				dx, dy := int64(p.x)-int64(s.cursor.x), int64(p.y)-int64(s.cursor.y)
				quit = dx*dx+dy*dy >= 16
			}
		}
		if quit {
			saverUser.NewProc("PostMessageW").Call(hwnd, 0x0010, 0, 0) // WM_CLOSE
			return 0
		}
	}
	v, _, _ := saverDefault.Call(hwnd, msg, wp, lp)
	return v
}
