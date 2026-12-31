package main

import (
	"image/color"
	"image/png"
	"os"
	"testing"
)

// Check the packaged QR alone, never a screenshot or an online destination.
func TestOfficialAccountPNG(t *testing.T) {
	f, err := os.Open("data/OfficialAccount.png")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	img, err := png.Decode(f)
	if err != nil {
		t.Fatal(err)
	}
	const cells = 51
	w := img.Bounds().Dx()
	if w != img.Bounds().Dy() || w%cells != 0 || w < cells*5 {
		t.Fatal("bad module alignment")
	}
	cell := w / cells
	dark := 0
	for y := 0; y < cells; y++ {
		for x := 0; x < cells; x++ {
			value := color.GrayModel.Convert(img.At(x*cell+cell/2, y*cell+cell/2)).(color.Gray).Y
			if value < 128 {
				dark++
			}
			if (x < 4 || y < 4 || x >= cells-4 || y >= cells-4) && value < 250 {
				t.Fatalf("quiet zone missing at (%d,%d)", x, y)
			}
		}
	}
	if dark < 500 || dark > 1350 {
		t.Fatalf("unexpected count of black modules %d", dark)
	}
	t.Logf("QR %dx%d, %d pixels/module, %d dark modules", w, w, cell, dark)
}
