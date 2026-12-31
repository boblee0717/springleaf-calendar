//go:build windows && win7

package main

import (
	"encoding/binary"
	"unsafe"
)

// Classic VGA drivers can leave the client area entirely unpainted on a
// halftone StretchDIBits of a large top-down 32-bit bitmap. Scale on the CPU
// and give GDI an unscaled bottom-up 24-bit bitmap in bounded strips.
func (d *dib) drawScaled(dc uintptr, x, y, w, h int, smooth bool) {
	if dc == 0 || d == nil || d.w <= 0 || d.h <= 0 || w <= 0 || h <= 0 || w > 65536 || h > 65536 ||
		int64(d.w)*int64(d.h)*4 != int64(len(d.data)) {
		return
	}
	stride := (3*w + 3) &^ 3
	rows := min(h, 128)
	var header [40]byte
	binary.LittleEndian.PutUint32(header[:], 40)
	binary.LittleEndian.PutUint32(header[4:], uint32(w))
	binary.LittleEndian.PutUint32(header[8:], uint32(rows))
	binary.LittleEndian.PutUint16(header[12:], 1)
	binary.LittleEndian.PutUint16(header[14:], 24)
	mem, _, _ := gdi.NewProc("CreateCompatibleDC").Call(dc)
	if mem != 0 {
		defer gdi.NewProc("DeleteDC").Call(mem)
	}
	var pixels *byte
	var strip []byte
	if mem != 0 {
		bmp, _, _ := gdi.NewProc("CreateDIBSection").Call(dc, uintptr(unsafe.Pointer(&header[0])), 0, uintptr(unsafe.Pointer(&pixels)), 0, 0)
		if bmp != 0 {
			defer gdi.NewProc("DeleteObject").Call(bmp)
			if pixels != nil {
				old, _, _ := gdi.NewProc("SelectObject").Call(mem, bmp)
				if old != 0 && old != ^uintptr(0) {
					defer gdi.NewProc("SelectObject").Call(mem, old)
					strip = unsafe.Slice(pixels, stride*rows)
				}
			}
		}
	}
	blit := strip != nil
	if !blit {
		strip = make([]byte, stride*rows)
	}
	bitBlt := gdi.NewProc("BitBlt")
	flush := gdi.NewProc("GdiFlush")
	put := gdi.NewProc("SetDIBitsToDevice")
	for top := 0; top < h; top += rows {
		n := min(rows, h-top)
		for i := 0; i < n; i++ {
			pos := (rows - 1 - i) * stride
			d.scaledBGRRow(strip[pos:pos+stride], w, h, top+i, smooth)
		}
		if blit {
			ok, _, _ := bitBlt.Call(dc, uintptr(x), uintptr(y+top), uintptr(w), uintptr(n), mem, 0, 0, 0x00cc0020)
			flushed, _, _ := flush.Call() // Do not overwrite a DIB still in GDI's batch.
			if ok != 0 && flushed != 0 {
				continue
			}
		}
		binary.LittleEndian.PutUint32(header[8:], uint32(n))
		put.Call(dc, uintptr(x), uintptr(y+top), uintptr(w), uintptr(n), 0, 0, 0, uintptr(n), uintptr(unsafe.Pointer(&strip[(rows-n)*stride])), uintptr(unsafe.Pointer(&header[0])), 0)
	}
}
