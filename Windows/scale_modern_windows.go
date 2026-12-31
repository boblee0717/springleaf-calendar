//go:build windows && !win7

package main

import "unsafe"

func (d *dib) drawScaled(dc uintptr, x, y, w, h int, smooth bool) {
	if d == nil || len(d.data) == 0 || w <= 0 || h <= 0 {
		return
	}
	header := d.info()
	mode := uintptr(3) // COLORONCOLOR for QR modules
	if smooth {
		mode = 4
	} // HALFTONE
	old, _, _ := gdi.NewProc("SetStretchBltMode").Call(dc, mode)
	gdi.NewProc("SetBrushOrgEx").Call(dc, 0, 0, 0)
	gdi.NewProc("StretchDIBits").Call(dc, uintptr(x), uintptr(y), uintptr(w), uintptr(h), 0, 0, uintptr(d.w), uintptr(d.h),
		uintptr(unsafe.Pointer(&d.data[0])), uintptr(unsafe.Pointer(&header[0])), 0, 0x00cc0020)
	if old != 0 {
		gdi.NewProc("SetStretchBltMode").Call(dc, old)
	}
}
