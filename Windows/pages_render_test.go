package main

import (
	"image"
	"image/color"
	"image/draw"
	"image/jpeg"
	"os"
	"testing"
	"time"
)

// Run the exhaustive check on the host. The same pixels go to GDI on Windows.
func TestFullEdition(t *testing.T) {
	if os.Getenv("LEAF_FULL_CHECK") != "1" {
		t.Skip("set LEAF_FULL_CHECK=1 for every day")
	}
	for _, theme := range []string{"mao", "jay"} {
		loader := loadCalendar
		if theme == "jay" {
			loader = loadSongs
		}
		cal, err := loader()
		if err != nil {
			t.Fatal(err)
		}
		for i, r := range cal {
			date, err := time.Parse("2006-01-02", r.Key)
			if err != nil || dayNumber(date) != i {
				t.Fatalf("day %d date %s", i, r.Key)
			}
			img, err := loadThemedPage(date, theme)
			if err != nil {
				t.Fatal(err)
			}
			if img.Bounds() != image.Rect(0, 0, 2560, 1440) {
				t.Fatal("bounds")
			}
			mask, err := loadText(theme, i)
			if err != nil {
				t.Fatal(err)
			}
			a := mask.Bounds()
			// Validate that the crop didn't touch a glyph on any side.
			n := 0
			for y := a.Min.Y; y < a.Max.Y; y++ {
				for x := a.Min.X; x < a.Max.X; x++ {
					_, _, _, alpha := mask.At(x, y).RGBA()
					if alpha == 0 {
						continue
					}
					if x == 0 || y == 0 || x == a.Max.X-1 || y == a.Max.Y-1 {
						t.Fatalf("%s letter touches clip at %d,%d", r.Key, x, y)
					}
					n++
				}
			}
			if n < 4200 {
				t.Fatalf("%s empty text layer %d", r.Key, n)
			}
			if i == 1 || i == 3 || i == 4 || i == 5 || i == 15 || i == 365 {
				if err := os.MkdirAll(".work/samples", 0700); err != nil {
					t.Fatal(err)
				}
				file, e := os.Create(".work/samples/win-" + theme + "-" + r.Key + ".jpg")
				if e != nil {
					t.Fatal(e)
				}
				thumb := image.NewRGBA(image.Rect(0, 0, 1280, 720))
				draw.Draw(thumb, thumb.Bounds(), image.NewUniform(color.White), image.Point{}, draw.Src)
				for y := 0; y < 720; y++ {
					for x := 0; x < 1280; x++ {
						thumb.Set(x, y, img.At(x*2, y*2))
					}
				}
				if err = jpeg.Encode(file, thumb, &jpeg.Options{Quality: 96}); err != nil {
					t.Fatal(err)
				}
				if err = file.Close(); err != nil {
					t.Fatal(err)
				}
			}
		}
	}
}
