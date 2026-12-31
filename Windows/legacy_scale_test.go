package main

import (
	"bytes"
	"image/png"
	"os"
	"testing"
)

// Distinct blue, green and red values catch channel swaps and vertical flips.
// The fourth byte must not be included in the BGR24 output or affect its color.
func TestScaledBGRRow(t *testing.T) {
	src := &dib{w: 2, h: 2, data: []byte{
		0, 40, 255, 7, 40, 120, 0, 0,
		80, 40, 0, 255, 200, 200, 255, 19,
	}}
	check := func(d *dib, width, height, row int, smooth bool, want []byte) {
		t.Helper()
		// Include both the DWORD alignment padding and a guard after the row.
		buf := bytes.Repeat([]byte{0xa5}, ((3*width+3)&^3)+5)
		original := bytes.Clone(buf)
		d.scaledBGRRow(buf, width, height, row, smooth)
		if !bytes.Equal(buf[:3*width], want) {
			t.Fatalf("%dx%d to %dx%d row %d smooth=%v: got %v want %v", d.w, d.h, width, height, row, smooth, buf[:3*width], want)
		}
		if !bytes.Equal(buf[3*width:], original[3*width:]) {
			t.Fatal("row write crossed into padding", width, row)
		}
	}
	for _, smooth := range []bool{true, false} {
		check(src, 2, 2, 0, smooth, []byte{0, 40, 255, 40, 120, 0})
		check(src, 2, 2, 1, smooth, []byte{80, 40, 0, 200, 200, 255})
		single := &dib{w: 1, h: 1, data: []byte{17, 23, 91, 0}}
		for _, width := range []int{1, 2, 3, 4, 567} {
			check(single, width, 3, 2, smooth, bytes.Repeat([]byte{17, 23, 91}, width))
		}
	}
	// At 2x magnification the clamped source coordinates are 0, 1/4, 3/4, 1.
	check(src, 4, 4, 0, true, []byte{0, 40, 255, 10, 60, 191, 30, 100, 64, 40, 120, 0})
	check(src, 4, 4, 1, true, []byte{20, 40, 191, 35, 65, 159, 65, 115, 96, 80, 140, 64})
	check(src, 4, 4, 2, true, []byte{60, 40, 64, 85, 75, 96, 135, 145, 159, 160, 180, 191})
	check(src, 4, 4, 3, true, []byte{80, 40, 0, 110, 80, 64, 170, 160, 191, 200, 200, 255})
	// The center averages four samples. In particular 127.5 rounds to 128.
	check(src, 1, 1, 0, true, []byte{80, 100, 128})
	check(src, 1, 2, 0, true, []byte{20, 80, 128})
	check(src, 2, 1, 0, true, []byte{40, 40, 128, 120, 160, 128})
	check(src, 4, 4, 1, false, []byte{0, 40, 255, 0, 40, 255, 40, 120, 0, 40, 120, 0})
}

// Use the shipped QR to check the sampling position at two module sizes.
// A resize that blends a black cell with a white neighbor will fail here.
func TestScaledBGRRowQRCode(t *testing.T) {
	f, err := os.Open("data/OfficialAccount.png")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	img, err := png.Decode(f)
	if err != nil {
		t.Fatal(err)
	}
	src := makeDIB(img)
	for _, size := range []int{51 * 5, 51 * 7} {
		row := make([]byte, 3*size)
		for y := 0; y < size; y++ {
			src.scaledBGRRow(row, size, size, y, false)
			sy := (2*y + 1) * src.h / (2 * size)
			for x := 0; x < size; x++ {
				sx := (2*x + 1) * src.w / (2 * size)
				i := 4 * (sy*src.w + sx)
				if !bytes.Equal(row[3*x:3*x+3], src.data[i:i+3]) {
					t.Fatalf("QR %d pixel (%d,%d) does not match source (%d,%d)", size, x, y, sx, sy)
				}
			}
		}
	}
}
