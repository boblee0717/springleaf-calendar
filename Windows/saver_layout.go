package main

import "image"

// A single 16:9 painting carries both the lettering and illustration. On normal
// laptop and desktop screens keep it full bleed, trimming a little more from
// the illustration side to preserve the text's left margin even at 3:2.
func fullBleed(size image.Point, page *dib) bool {
	return size.X > 0 && size.Y > 0 && page.w*9 == page.h*16 &&
		size.X*2 >= size.Y*3 && size.X*5 <= size.Y*9
}

func desktopSize(displays []image.Rectangle) image.Point {
	if len(displays) == 0 {
		return image.Point{}
	}
	first := displays[0].Size()
	for _, r := range displays[1:] {
		if r.Dx()*first.Y != first.X*r.Dy() {
			return image.Point{}
		}
	}
	return first
}

// The Windows desktop shares one image across displays. Crop source pixels
// once, without resampling. Let DWPOS_FIT do the final equal-axis scaling.
// Mixed aspect ratios, unknown geometry and extreme ratios keep the whole page.
func desktopCrop(size image.Point, page *dib) image.Rectangle {
	w, h := page.w, page.h
	if fullBleed(size, page) {
		if size.X*h < size.Y*w {
			w = (h*size.X + size.Y/2) / size.Y
		} else {
			h = (w*size.Y + size.X/2) / size.X
		}
	}
	x, y := (page.w-w)*42/100, (page.h-h)/2
	return image.Rect(x, y, x+w, y+h)
}

func (d *dib) forDesktop(size image.Point) *dib {
	r := desktopCrop(size, d)
	if r.Dx() == d.w && r.Dy() == d.h {
		return d
	}
	out := &dib{w: r.Dx(), h: r.Dy(), data: make([]byte, 4*r.Dx()*r.Dy())}
	stride := 4 * r.Dx()
	for y := 0; y < r.Dy(); y++ {
		pos := 4 * ((r.Min.Y+y)*d.w + r.Min.X)
		copy(out.data[y*stride:(y+1)*stride], d.data[pos:pos+stride])
	}
	return out
}

// The saver has a per-monitor clip. Give the full-bleed image a few pixels
// of overscan for movement. Elsewhere, move only in existing spare margins.
// The system's small preview always shows the complete, stationary painting.
func saverFrame(r image.Rectangle, frame *dib, preview bool, offset int) image.Rectangle {
	axis := [...]int{-1, 0, 1, 1, 1, 0, -1, -1}
	ax, ay := axis[offset%8], axis[(offset+2)%8]
	w, h := r.Dx(), r.Dy()
	shift := min(w, h) / 250
	if !preview && fullBleed(r.Size(), frame) {
		w, h = w+2*shift, h+2*shift
		if w*frame.h > h*frame.w {
			h = (w*frame.h + frame.w - 1) / frame.w
		} else {
			w = (h*frame.w + frame.h - 1) / frame.h
		}
		x := r.Min.X - shift - (w-r.Dx()-2*shift)*42/100 + ax*shift
		y := r.Min.Y - (h-r.Dy())/2 + ay*shift
		return image.Rect(x, y, x+w, y+h)
	}
	if preview {
		shift = 0
	}
	if w*frame.h > h*frame.w {
		w = max(1, h*frame.w/frame.h)
	} else {
		h = max(1, w*frame.h/frame.w)
	}
	mx, my := (r.Dx()-w)/2, (r.Dy()-h)/2
	// The fitted image has slack on only one axis, so use a triangular
	// sequence rather than pausing at the corners of the two-axis path.
	phase := [...]int{-2, -1, 0, 1, 2, 1, 0, -1}
	x := r.Min.X + mx + phase[offset%8]*min(mx, shift)/2
	y := r.Min.Y + my + phase[offset%8]*min(my, shift)/2
	return image.Rect(x, y, x+w, y+h)
}
