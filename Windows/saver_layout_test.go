package main

import (
	"bytes"

	"image"
	"testing"
)

func TestSaverFit(t *testing.T) {
	frame := &dib{w: 2560, h: 1440}
	pages, err := loadCalendar()
	if err != nil || len(pages) != 366 {
		t.Fatalf("invalid calendar %d %v", len(pages), err)
	}
	bounds := make([]image.Rectangle, len(pages))
	for i := range pages {
		region := image.Rect(248, 120, 1220, 395)
		for _, kind := range []string{choiceMao, choiceJay} {
			size, e := textSize(kind, i)
			if e != nil || size.X < 1 || size.Y < 1 {
				t.Fatalf("missing text %d: %v", i, e)
			}
			region = region.Union(image.Rectangle{Max: size}.Add(image.Pt(238, 395)))
		}
		bounds[i] = region
	}
	for _, screen := range []struct {
		w, h  int
		bleed bool
	}{
		{1920, 1080, true}, {2560, 1440, true}, {3840, 2160, true}, {1366, 768, true},
		{1280, 800, true}, {1920, 1200, true}, {2880, 1800, true},
		{2160, 1440, true}, {2256, 1504, true}, {3000, 2000, true},
		{1, 1, false}, {240, 180, false}, {1280, 1024, false}, {1080, 1920, false},
		{3440, 1440, false}, {5120, 1440, false},
	} {
		box := image.Rect(-screen.w, 100, 0, 100+screen.h)
		full := image.Rect(0, 0, frame.w, frame.h)
		crop := desktopCrop(box.Size(), frame)
		if !crop.In(full) || crop.Empty() {
			t.Fatalf("bad desktop crop %v for %v", crop, box)
		}
		if screen.bleed {
			if delta := crop.Dx()*box.Dy() - crop.Dy()*box.Dx(); delta < -max(box.Dx(), box.Dy()) || delta > max(box.Dx(), box.Dy()) {
				t.Fatalf("desktop distorted %v vs %v", crop, box)
			}
		} else if crop != full {
			t.Fatalf("extreme aspect ratio cropped %v", box)
		}
		for _, preview := range []bool{true, false} {
			first := saverFrame(box, frame, preview, 0)
			for offset := 0; offset < 8; offset++ {
				r := saverFrame(box, frame, preview, offset)
				if r.Empty() {
					t.Fatal("empty frame")
				}
				if delta := r.Dx()*9 - r.Dy()*16; delta < -16 || delta > 16 {
					t.Fatalf("distorted %v in %v", r, box)
				}
				if preview && r != first {
					t.Fatal("system preview moved")
				}
				if !preview && box.Dx() > 500 && offset > 0 && r == first {
					t.Fatalf("screen saver not moving %v", box)
				}
				if !preview && screen.bleed {
					if !box.In(r) {
						t.Fatalf("unexpected border %v in %v", r, box)
					}
				} else if !r.In(box) {
					t.Fatalf("should fit %v within %v", r, box)
				}
				for i, row := range pages {
					// Conservative union of the date, every quote and attribution.
					safe := bounds[i]
					if !safe.In(crop) {
						t.Fatalf("desktop loses text %s %v", row.Key, box)
					}
					lettering := image.Rect(r.Min.X+safe.Min.X*r.Dx()/frame.w, r.Min.Y+safe.Min.Y*r.Dy()/frame.h,
						r.Min.X+(safe.Max.X*r.Dx()+frame.w-1)/frame.w, r.Min.Y+(safe.Max.Y*r.Dy()+frame.h-1)/frame.h)
					if !lettering.In(box) {
						t.Fatalf("saver loses text %s %v %v", row.Key, box, lettering)
					}
				}
			}
		}
	}
}

func TestDesktopCrop(t *testing.T) {
	primary := image.Rect(0, 0, 1920, 1200)
	secondary := image.Rect(-1280, 0, 0, 800)
	tall := image.Rect(1920, 0, 3000, 1920)
	page := &dib{w: 2560, h: 1440, data: make([]byte, 2560*1440*4)}
	for i := range page.data {
		page.data[i] = byte(i % 251)
	}
	if size := desktopSize([]image.Rectangle{primary, secondary}); size != primary.Size() {
		t.Fatal("same ratio screens should fill")
	}
	if size := desktopSize([]image.Rectangle{primary, tall}); size != (image.Point{}) || page.forDesktop(size) != page {
		t.Fatal("mixed aspect ratios must keep the whole painting")
	}
	for _, p := range []image.Point{{X: 1920, Y: 1200}, {X: 2160, Y: 1440}, {X: 1920, Y: 1080}, {X: 3840, Y: 1080}, {X: 1080, Y: 1920}} {
		crop := desktopCrop(p, page)
		got := page.forDesktop(p)
		if got.w != crop.Dx() || got.h != crop.Dy() {
			t.Fatal("bad crop dimensions")
		}
		for y := 0; y < got.h; y++ {
			start := ((crop.Min.Y+y)*page.w + crop.Min.X) * 4
			if !bytes.Equal(got.data[y*got.w*4:(y+1)*got.w*4], page.data[start:start+got.w*4]) {
				t.Fatalf("modified pixels in %v row %d", p, y)
			}
		}
		t.Logf("display %v uses %v", p, crop)
	}
}
