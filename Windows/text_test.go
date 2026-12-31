package main

import (
	"bytes"
	"crypto/sha256"
	"fmt"
	"image"
	"image/color"
	"image/draw"
	"image/png"
	"os"
	"path/filepath"
	"testing"
)

func TestPackedText(t *testing.T) {
	if _, err := loadText("unknown", 0); err == nil {
		t.Fatal("invalid theme accepted")
	}
	if _, err := textSize("mao", 366); err == nil {
		t.Fatal("invalid day accepted")
	}
	root := os.Getenv("LEAF_ORIGINAL_TEXT")
	hash := sha256.New()
	var srcBytes int64
	for _, theme := range []string{"mao", "jay"} {
		for i := 0; i < 366; i++ {
			size, err := textSize(theme, i)
			if err != nil || size != image.Pt(1040, 466) {
				t.Fatalf("invalid size %s/%d %v: %v", theme, i, size, err)
			}
			layer, err := loadText(theme, i)
			if err != nil {
				t.Fatalf("decode %s/%d: %v", theme, i, err)
			}
			pixels := layer.(*image.NRGBA).Pix
			hash.Write(pixels)
			if root != "" {
				srcBytes += compareOriginal(t, root, theme, i, layer)
			}
		}
	}
	got := fmt.Sprintf("%x", hash.Sum(nil))
	// Pinned checksum of the original raw NRGBA rasters, in day order, Mao then Jay.
	const want = "8e2155057b5fbebb25e739dd099cf06a9710643cead96189c5b55e55663352e9"
	if got != want {
		t.Fatalf("lossless text checksum changed: got %s, want %s", got, want)
	}
	t.Logf("732 NRGBA layers, SHA256 %s; atlas %d bytes, reference %d bytes", got, len(textMap)+len(textAtlas), srcBytes)
}

func compareOriginal(t *testing.T, root, theme string, index int, got image.Image) int64 {
	t.Helper()
	sub := "quotes"
	if theme == "jay" {
		sub = "jay/quotes"
	}
	name := filepath.Join(root, sub, fmt.Sprintf("%d.png", index))
	data, err := os.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	want, err := png.Decode(bytes.NewReader(data))
	if err != nil {
		t.Fatal(err)
	}
	if want.Bounds() != got.Bounds() || !bytes.Equal(want.(*image.NRGBA).Pix, got.(*image.NRGBA).Pix) {
		t.Fatalf("raw RGBA differs: %s", name)
	}
	composite := func(src image.Image) []byte {
		dst := image.NewRGBA(src.Bounds())
		bg := color.RGBA{R: uint8(index), G: uint8(index * 5), B: uint8(index * 31), A: 255}
		draw.Draw(dst, dst.Bounds(), image.NewUniform(bg), image.Point{}, draw.Src)
		draw.Draw(dst, dst.Bounds(), src, image.Point{}, draw.Over)
		return dst.Pix
	}
	if !bytes.Equal(composite(want), composite(got)) {
		t.Fatalf("composite differs: %s", name)
	}
	return int64(len(data))
}
