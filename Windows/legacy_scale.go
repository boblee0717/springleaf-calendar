package main

// Map the center of an output pixel to a clamped source position in 8.8
// fixed point. Intermediate products can exceed 32 bits on a large display.
func samplePosition(pixel, src, dst int) int {
	n := int((2*int64(pixel)+1)*int64(src)*128/int64(dst)) - 128
	return max(0, min(n, (src-1)*256))
}

// The source is top-down BGRA. Write just the BGR triplets for one scanline.
// Alignment and bottom-up ordering belong to the destination bitmap.
func (d *dib) scaledBGRRow(dst []byte, width, height, row int, smooth bool) {
	if !smooth {
		sy := int((2*int64(row) + 1) * int64(d.h) / (2 * int64(height)))
		for x := 0; x < width; x++ {
			sx := int((2*int64(x) + 1) * int64(d.w) / (2 * int64(width)))
			i := (sy*d.w + sx) * 4
			copy(dst[3*x:3*x+3], d.data[i:i+3])
		}
		return
	}
	y := samplePosition(row, d.h, height)
	a, b := (y>>8)*d.w*4, min(d.h-1, (y>>8)+1)*d.w*4
	fy := y & 255
	for x := 0; x < width; x++ {
		u := samplePosition(x, d.w, width)
		l, r := (u>>8)*4, min(d.w-1, (u>>8)+1)*4
		fx := u & 255
		for c := 0; c < 3; c++ {
			t := int(d.data[a+l+c])*(256-fx) + int(d.data[a+r+c])*fx
			v := int(d.data[b+l+c])*(256-fx) + int(d.data[b+r+c])*fx
			dst[3*x+c] = byte((t*(256-fy) + v*fy + 32768) >> 16)
		}
	}
}
