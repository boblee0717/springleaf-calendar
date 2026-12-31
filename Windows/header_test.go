package main

import (
	"bytes"
	"image"
	"image/color"
	"image/png"
	"os"
	"testing"
	"time"
)

func TestDateMaskIntegrity(t *testing.T) {
	h, err := readDateMasks()
	if err != nil {
		t.Fatal(err)
	}
	for key, r := range h.Frames {
		rect := image.Rect(r[0], r[1], r[0]+r[2], r[1]+r[3])
		if !rect.In(h.alpha.Rect) {
			t.Fatalf("%s is outside atlas", key)
		}
		n := 0
		for y := rect.Min.Y; y < rect.Max.Y; y++ {
			for x := rect.Min.X; x < rect.Max.X; x++ {
				if h.alpha.AlphaAt(x, y).A < 64 {
					continue
				}
				if x == rect.Min.X || x == rect.Max.X-1 || y == rect.Min.Y || y == rect.Max.Y-1 {
					t.Fatalf("clipped mask %s at %d,%d", key, x, y)
				}
				n++
			}
		}
		if n < 30 {
			t.Fatalf("blank mask %s", key)
		}
	}
}

func TestCivilDateLookup(t *testing.T) {
	h, err := readDateMasks()
	if err != nil {
		t.Fatal(err)
	}
	day := time.Date(2020, 1, 1, 0, 0, 0, 0, time.UTC)
	for i := 0; i < 29220; i++ {
		key := headerMoon(day)
		if _, ok := h.Frames[key]; !ok {
			t.Fatalf("missing %v %s", day, key)
		}
		day = day.AddDate(0, 0, 1)
	}
	for value, want := range map[string]string{
		"2019-12-31T23:59:59-11:00": "",
		"2025-07-25T00:00:00+14:00": "moon18-1",
		"2026-12-31T23:59:59-11:00": "moon11-23",
		"2027-01-01T00:00:00+14:00": "moon11-24",
		"2027-02-06T23:59:59-11:00": "moon1-1",
		"2027-09-15T00:00:00+08:00": "moon8-15",
		"2100-01-01T00:00:00+14:00": "",
	} {
		d, err := time.Parse(time.RFC3339, value)
		if err != nil {
			t.Fatal(err)
		}
		if got := headerMoon(d); got != want {
			t.Errorf("%s: got %s, want %s", value, got, want)
		}
	}
}

func TestDrawHeader(t *testing.T) {
	img := image.NewRGBA(image.Rect(230, 110, 1060, 420))
	var last []byte
	day := time.Date(2026, 12, 31, 12, 0, 0, 0, time.UTC)
	for i := 0; i < 440; i++ {
		for k := range img.Pix {
			img.Pix[k] = 0
		}
		err := drawHeader(img, day, color.RGBA{39, 31, 26, 255}, color.RGBA{172, 48, 34, 255}, color.RGBA{89, 60, 44, 255}, color.RGBA{255, 239, 209, 255})
		if err != nil {
			t.Fatal(err)
		}
		if bytes.Equal(last, img.Pix) {
			t.Fatalf("repeated image at %v", day)
		}
		last = append(last[:0], img.Pix...)
		if i == 0 && os.Getenv("HEADER_PREVIEW") != "" {
			f, err := os.Create(os.Getenv("HEADER_PREVIEW"))
			if err != nil {
				t.Fatal(err)
			}
			if err := png.Encode(f, img); err != nil {
				t.Fatal(err)
			}
			if err := f.Close(); err != nil {
				t.Fatal(err)
			}
		}
		day = day.AddDate(0, 0, 1)
	}
	for _, y := range []int{1808, 2019, 2100, 2500} {
		d := time.Date(y, 1, 1, 0, 0, 0, 0, time.UTC)
		if err := drawHeader(img, d, color.RGBA{A: 255}, color.RGBA{A: 255}, color.RGBA{A: 255}, color.RGBA{A: 255}); err != nil {
			t.Fatal(err)
		}
	}
}
