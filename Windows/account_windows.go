package main

import (
	"bytes"
	_ "embed"
	"errors"
	"image"
	"image/draw"
	"image/png"
	"syscall"
	"unsafe"
)

//go:embed data/OfficialAccount.png
var accountPNG []byte

const (
	accountClass   = "SpringLeafOfficialAccount"
	accountTitle   = "BobLee 的流水账"
	accountHint    = "微信扫一扫，关注公众号"
	accountWidth   = 352
	accountHeight  = 484
	accountModules = 51 // Includes the white quiet zone in the bundled image.
)

type accountWindow struct {
	registered                    bool
	hwnd, closeButton, buttonFont uintptr
	dpi                           int
	qr                            *dib
}

func accountCode() (*dib, error) {
	cfg, err := png.DecodeConfig(bytes.NewReader(accountPNG))
	if err != nil || cfg.Width != cfg.Height || cfg.Width < 180 || cfg.Width > 4096 || cfg.Width%accountModules != 0 {
		return nil, errors.New("公众号二维码尺寸无效")
	}
	src, err := png.Decode(bytes.NewReader(accountPNG))
	if err != nil {
		return nil, errors.New("无法读取公众号二维码")
	}
	// Composite transparency on a white background, preserving the quiet zone.
	white := image.NewRGBA(src.Bounds())
	draw.Draw(white, white.Bounds(), image.White, image.Point{}, draw.Src)
	draw.Draw(white, white.Bounds(), src, src.Bounds().Min, draw.Over)
	return makeDIB(white), nil
}

func (a *application) openAccount() error {
	q := &a.account
	if q.qr == nil {
		qr, err := accountCode()
		if err != nil {
			return err
		}
		q.qr = qr
	}
	// Register once. Repeated opens must not consume Windows callback slots.
	if !q.registered {
		cursor, _, _ := user.NewProc("LoadCursorW").Call(0, 32512)
		white, _, _ := gdi.NewProc("GetStockObject").Call(0)
		wc := saverClass{callback: syscall.NewCallback(a.accountProc), name: wide(accountClass), instance: a.instance, icon: a.icon, cursor: cursor, background: white}
		if ok, _, e := user.NewProc("RegisterClassW").Call(uintptr(unsafe.Pointer(&wc))); ok == 0 {
			return apiErr("准备公众号窗口", e)
		}
		q.registered = true
	}
	owner := accountBounds(a.hwnd)
	center := owner.Min.Add(owner.Size().Div(2))
	hwnd, _, err := user.NewProc("CreateWindowExW").Call(1, uintptr(unsafe.Pointer(wide(accountClass))), uintptr(unsafe.Pointer(wide("关注公众号"))),
		0x82c80000, uintptr(center.X-accountWidth/2), uintptr(center.Y-accountHeight/2), accountWidth, accountHeight, a.hwnd, 0, a.instance, 0)
	if hwnd == 0 {
		return apiErr("打开公众号窗口", err)
	}
	q.hwnd = hwnd
	button, _, err := user.NewProc("CreateWindowExW").Call(0, uintptr(unsafe.Pointer(wide("BUTTON"))), uintptr(unsafe.Pointer(wide("关闭"))),
		0x50010000, 0, 0, 1, 1, hwnd, 2, a.instance, 0) // IDCANCEL
	if button == 0 {
		user.NewProc("DestroyWindow").Call(hwnd)
		return apiErr("创建关闭按钮", err)
	}
	q.closeButton = button
	q.layout(windowDPI(hwnd), owner)
	user.NewProc("EnableWindow").Call(a.hwnd, 0)
	user.NewProc("ShowWindow").Call(hwnd, 5)
	user.NewProc("SetForegroundWindow").Call(hwnd)
	user.NewProc("SetFocus").Call(button)
	return nil
}

func (a *application) accountProc(hwnd, msg, wp, lp uintptr) uintptr {
	q := &a.account
	switch msg {
	case 0x000f:
		q.paint(hwnd)
		return 0
	case 0x02e0: // WM_DPICHANGED on Windows 10/11. Windows 7 uses system DPI.
		if q.closeButton != 0 {
			q.layout(int(wp&0xffff), accountBounds(hwnd))
		}
		return 0
	case 0x0111:
		if wp&0xffff != 2 {
			return 0
		}
		fallthrough
	case 0x0010:
		user.NewProc("EnableWindow").Call(a.hwnd, 1)
		user.NewProc("DestroyWindow").Call(hwnd)
		user.NewProc("SetForegroundWindow").Call(a.hwnd)
		user.NewProc("SetFocus").Call(a.controls[idAccount])
		return 0
	case 0x0002:
		if q.buttonFont != 0 {
			gdi.NewProc("DeleteObject").Call(q.buttonFont)
		}
		q.buttonFont, q.hwnd, q.closeButton = 0, 0, 0
		return 0
	}
	value, _, _ := user.NewProc("DefWindowProcW").Call(hwnd, msg, wp, lp)
	return value
}

func accountBounds(hwnd uintptr) image.Rectangle {
	var r saverRect
	user.NewProc("GetWindowRect").Call(hwnd, uintptr(unsafe.Pointer(&r)))
	return image.Rect(int(r.left), int(r.top), int(r.right), int(r.bottom))
}
func accountWorkArea(hwnd uintptr) image.Rectangle {
	var info struct {
		Size          uint32
		Monitor, Work saverRect
		Flags         uint32
	}
	info.Size = uint32(unsafe.Sizeof(info))
	m, _, _ := user.NewProc("MonitorFromWindow").Call(hwnd, 2)
	if ok, _, _ := user.NewProc("GetMonitorInfoW").Call(m, uintptr(unsafe.Pointer(&info))); ok == 0 {
		params.Call(0x0030, 0, uintptr(unsafe.Pointer(&info.Work)), 0)
	}
	r := info.Work
	return image.Rect(int(r.left), int(r.top), int(r.right), int(r.bottom))
}

func accountPlacement(owner, work image.Rectangle, frame image.Point, dpi int) (image.Rectangle, int) {
	if work.Empty() {
		work = owner
	}
	dpi = max(72, min(dpi, min((work.Dx()-frame.X-16)*96/accountWidth, (work.Dy()-frame.Y-16)*96/accountHeight)))
	size := image.Pt((accountWidth*dpi+48)/96, (accountHeight*dpi+48)/96).Add(frame)
	p := owner.Min.Add(owner.Size().Sub(size).Div(2))
	p.X = max(work.Min.X, min(p.X, work.Max.X-size.X))
	p.Y = max(work.Min.Y, min(p.Y, work.Max.Y-size.Y))
	return image.Rectangle{Min: p, Max: p.Add(size)}, dpi
}
func (q *accountWindow) px(v int) int { return (v*q.dpi + 48) / 96 }
func (q *accountWindow) codeRect() image.Rectangle {
	side := accountModules * max(5, q.px(6))
	top := q.px(80) + (q.px(340)-side)/2
	left := (q.px(accountWidth) - side) / 2
	return image.Rect(left, top, left+side, top+side)
}
func (q *accountWindow) font(size, weight int) uintptr {
	value, _, _ := gdi.NewProc("CreateFontW").Call(uintptr(-q.px(size)), 0, 0, 0, uintptr(weight), 0, 0, 0, 1, 0, 0, 5, 0, uintptr(unsafe.Pointer(wide(uiFont))))
	return value
}
func (q *accountWindow) layout(dpi int, owner image.Rectangle) {
	var client saverRect
	user.NewProc("GetClientRect").Call(q.hwnd, uintptr(unsafe.Pointer(&client)))
	frame := accountBounds(q.hwnd).Size().Sub(image.Pt(int(client.right), int(client.bottom)))
	box, scale := accountPlacement(owner, accountWorkArea(q.hwnd), frame, dpi)
	q.dpi = scale
	user.NewProc("SetWindowPos").Call(q.hwnd, 0, uintptr(box.Min.X), uintptr(box.Min.Y), uintptr(box.Dx()), uintptr(box.Dy()), 0x14)
	old := q.buttonFont
	q.buttonFont = q.font(15, 400)
	sendMessage.Call(q.closeButton, 0x30, q.buttonFont, 1)
	if old != 0 {
		gdi.NewProc("DeleteObject").Call(old)
	}
	user.NewProc("MoveWindow").Call(q.closeButton, uintptr(q.px(120)), uintptr(q.px(432)), uintptr(q.px(112)), uintptr(q.px(32)), 1)
	user.NewProc("InvalidateRect").Call(q.hwnd, 0, 1)
}

func (q *accountWindow) paint(hwnd uintptr) {
	var ps saverPaint
	dc, _, _ := user.NewProc("BeginPaint").Call(hwnd, uintptr(unsafe.Pointer(&ps)))
	defer user.NewProc("EndPaint").Call(hwnd, uintptr(unsafe.Pointer(&ps)))
	if dc == 0 || q.qr == nil || q.dpi == 0 {
		return
	}
	gdi.NewProc("SetBkMode").Call(dc, 1)
	line := func(s string, top, height, size, weight int, color uintptr) {
		face := q.font(size, weight)
		old, _, _ := gdi.NewProc("SelectObject").Call(dc, face)
		gdi.NewProc("SetTextColor").Call(dc, color)
		rect := saverRect{top: int32(q.px(top)), bottom: int32(q.px(top + height)), right: int32(q.px(accountWidth))}
		user.NewProc("DrawTextW").Call(dc, uintptr(unsafe.Pointer(wide(s))), ^uintptr(0), uintptr(unsafe.Pointer(&rect)), 0x825) // center, single line, no mnemonics
		gdi.NewProc("SelectObject").Call(dc, old)
		gdi.NewProc("DeleteObject").Call(face)
	}
	line(accountTitle, 18, 32, 21, 600, 0x211e1d)
	line(accountHint, 51, 25, 15, 400, 0x565456)
	// Use nearest-neighbor GDI sampling; the wallpaper renderer uses halftones.
	code, box := q.qr, q.codeRect()
	header := code.info()
	gdi.NewProc("SetStretchBltMode").Call(dc, 3) // COLORONCOLOR
	gdi.NewProc("StretchDIBits").Call(dc, uintptr(box.Min.X), uintptr(box.Min.Y), uintptr(box.Dx()), uintptr(box.Dy()), 0, 0, uintptr(code.w), uintptr(code.h),
		uintptr(unsafe.Pointer(&code.data[0])), uintptr(unsafe.Pointer(&header[0])), 0, 0x00cc0020)
}
