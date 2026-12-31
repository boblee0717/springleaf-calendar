package main

import (
	"bytes"
	"compress/flate"
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	"image"
	"io"
	"sync"
)

// An immutable atlas of repeated shapes preserves the original pre-rendered
// lettering. Each tile stores only alpha; the ink table restores the exact
// non-premultiplied RGB for each of the 256 possible coverage values.
//
//go:embed data/text/map.json
var textMap []byte

//go:embed data/text/atlas.bin
var textAtlas []byte

type textCatalog struct {
	Size  [2]int
	Inks  [][]byte
	Tiles [][4]int   // width, height, compressed offset, byte count
	Pages [][][4]int // left, top, tile number, ink number
}

var invalidText = errors.New("画历文字图层损坏")
var readTextCatalog = sync.OnceValues(func() (*textCatalog, error) {
	var c textCatalog
	if err := json.Unmarshal(textMap, &c); err != nil {
		return nil, err
	}
	w, h := c.Size[0], c.Size[1]
	if w < 1 || h < 1 || w > 2560 || h > 1440 || len(c.Pages) != 732 || len(c.Tiles) == 0 {
		return nil, invalidText
	}
	for _, ink := range c.Inks {
		if len(ink) != 256*3 {
			return nil, invalidText
		}
	}
	for _, t := range c.Tiles {
		if t[0] < 1 || t[0] > w || t[1] < 1 || t[1] > h || t[2] < 0 || t[3] <= 0 || t[2] > len(textAtlas)-t[3] {
			return nil, invalidText
		}
	}
	for _, layer := range c.Pages {
		if len(layer) == 0 {
			return nil, invalidText
		}
		for _, p := range layer {
			if p[2] < 0 || p[2] >= len(c.Tiles) || p[3] < 0 || p[3] >= len(c.Inks) {
				return nil, invalidText
			}
			tile := c.Tiles[p[2]]
			if p[0] < 0 || p[1] < 0 || p[0] > w-tile[0] || p[1] > h-tile[1] {
				return nil, invalidText
			}
		}
	}
	return &c, nil
})

func textLayer(theme string, index int) (*textCatalog, int, error) {
	if index < 0 || index >= 366 || (theme != "mao" && theme != "jay") {
		return nil, 0, fmt.Errorf("未知画历文字图层 %s/%d", theme, index)
	}
	if theme == "jay" {
		index += 366
	}
	c, err := readTextCatalog()
	return c, index, err
}

func textSize(theme string, index int) (image.Point, error) {
	c, _, err := textLayer(theme, index)
	if err != nil {
		return image.Point{}, err
	}
	return image.Pt(c.Size[0], c.Size[1]), nil
}

func loadText(theme string, index int) (image.Image, error) {
	c, n, err := textLayer(theme, index)
	if err != nil {
		return nil, err
	}
	dst := image.NewNRGBA(image.Rect(0, 0, c.Size[0], c.Size[1]))
	var buf []byte
	var src bytes.Reader
	dec := flate.NewReader(&src)
	defer dec.Close()
	for _, p := range c.Pages[n] {
		shape := c.Tiles[p[2]]
		w, h := shape[0], shape[1]
		src.Reset(textAtlas[shape[2] : shape[2]+shape[3]])
		if err := dec.(flate.Resetter).Reset(&src, nil); err != nil {
			return nil, err
		}
		if cap(buf) < w*h+1 {
			buf = make([]byte, w*h+1)
		}
		// Read one extra byte to detect both truncated and oversized payloads.
		if count, err := io.ReadFull(dec, buf[:w*h+1]); count != w*h || err != io.ErrUnexpectedEOF {
			return nil, invalidText
		}
		ink := c.Inks[p[3]]
		for y := 0; y < h; y++ {
			start := (p[1]+y)*dst.Stride + 4*p[0]
			row := dst.Pix[start : start+w*4]
			for x, a := range buf[y*w : (y+1)*w] {
				if a == 0 {
					continue
				}
				i := int(a) * 3
				row[4*x+0], row[4*x+1], row[4*x+2], row[4*x+3] = ink[i], ink[i+1], ink[i+2], a
			}
		}
	}
	return dst, nil
}
