// compacttext losslessly packs the two sets of pre-rendered quote layers.
// From Windows/ run: go run ./internal/compacttext -source .work/originals
// Input directory layout: quotes/{0..365}.png and jay/quotes/{0..365}.png.
package main

import (
	"bytes"
	"compress/flate"
	"encoding/json"
	"flag"
	"fmt"
	"image"
	"image/png"
	"log"
	"os"
	"path/filepath"
	"runtime"
	"sync"
)

type catalog struct {
	Size  [2]int
	Inks  [][]byte
	Tiles [][4]int   // width, height, compressed offset, compressed byte count
	Pages [][][4]int // left, top, tile number, ink number
}
type ink struct {
	rgb  [256 * 3]byte
	used [256]bool
}
type tile struct {
	w, h  int
	alpha string
}
type book struct {
	catalog
	inks  []ink
	tiles []tile
	ids   map[tile]int
}

func check(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
func (b *book) palette(c ink) int {
	// Keep exact RGB values for all alpha levels. Antialiasing may introduce
	// round-off, so recomputing RGB from the nominal ink would not be lossless.
next:
	for id, p := range b.inks {
		for a, used := range c.used {
			if used && p.used[a] && !bytes.Equal(c.rgb[3*a:3*a+3], p.rgb[3*a:3*a+3]) {
				continue next
			}
		}
		for a, used := range c.used {
			if used {
				p.used[a] = true
				copy(p.rgb[3*a:3*a+3], c.rgb[3*a:3*a+3])
			}
		}
		b.inks[id] = p
		return id
	}
	b.inks = append(b.inks, c)
	return len(b.inks) - 1
}
func (b *book) add(img *image.NRGBA) {
	w, h := img.Bounds().Dx(), img.Bounds().Dy()
	if len(b.Pages) == 0 {
		b.Size = [2]int{w, h}
	}
	if b.Size != [2]int{w, h} {
		log.Fatal("inconsistent image dimensions")
	}
	alpha := make([]byte, w*h)
	rows := make([]bool, h)
	for i := range alpha {
		v := img.Pix[4*i : 4*i+4]
		if v[3] != 0 {
			alpha[i] = v[3]
			rows[i/w] = true
		} else if v[0]|v[1]|v[2] != 0 {
			log.Fatal("unexpected RGB data in a transparent pixel")
		}
	}
	var page [][4]int
	// Cut on empty rows and columns only. Tiles need not correspond to letters.
	for top := 0; top < h; {
		if !rows[top] {
			top++
			continue
		}
		bottom := top
		var c ink
		cols := make([]bool, w)
		for bottom < h && rows[bottom] {
			for x, a := range alpha[bottom*w : (bottom+1)*w] {
				if a == 0 {
					continue
				}
				cols[x] = true
				off := 4 * (bottom*w + x)
				rgb := img.Pix[off : off+3]
				s := int(a) * 3
				if c.used[a] && !bytes.Equal(c.rgb[s:s+3], rgb) {
					log.Fatalf("mixed inks at (%d,%d)", x, bottom)
				}
				c.used[a] = true
				copy(c.rgb[s:s+3], rgb)
			}
			bottom++
		}
		pen := b.palette(c)
		for left := 0; left < w; {
			if !cols[left] {
				left++
				continue
			}
			right := left
			for right < w && cols[right] {
				right++
			}
			t, bt := top, bottom
			zero := func(y int) bool {
				for _, v := range alpha[y*w+left : y*w+right] {
					if v != 0 {
						return false
					}
				}
				return true
			}
			for zero(t) {
				t++
			}
			for zero(bt - 1) {
				bt--
			}
			pix := make([]byte, 0, (right-left)*(bt-t))
			for y := t; y < bt; y++ {
				pix = append(pix, alpha[y*w+left:y*w+right]...)
			}
			key := tile{right - left, bt - t, string(pix)}
			id, ok := b.ids[key]
			if !ok {
				id = len(b.tiles)
				b.tiles = append(b.tiles, key)
				b.ids[key] = id
			}
			page = append(page, [4]int{left, t, id, pen})
			left = right
		}
		top = bottom
	}
	if len(page) == 0 {
		log.Fatal("blank page")
	}
	b.Pages = append(b.Pages, page)
}

func (b *book) encode() []byte {
	for i := range b.inks {
		b.Inks = append(b.Inks, b.inks[i].rgb[:])
	}
	packed := make([][]byte, len(b.tiles))
	tasks := make(chan int, 32)
	var wg sync.WaitGroup
	for i := 0; i < 6 && i < runtime.GOMAXPROCS(0); i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			var out bytes.Buffer
			enc, err := flate.NewWriter(&out, flate.BestCompression)
			check(err)
			for id := range tasks {
				out.Reset()
				enc.Reset(&out)
				_, err = enc.Write([]byte(b.tiles[id].alpha))
				check(err)
				check(enc.Close())
				packed[id] = bytes.Clone(out.Bytes())
			}
		}()
	}
	for id := range b.tiles {
		tasks <- id
	}
	close(tasks)
	wg.Wait()
	var data []byte
	for i, t := range b.tiles {
		b.Tiles = append(b.Tiles, [4]int{t.w, t.h, len(data), len(packed[i])})
		data = append(data, packed[i]...)
	}
	return data
}
func main() {
	source := flag.String("source", "data", "source directory with quotes and jay/quotes")
	output := flag.String("out", "data/text", "destination")
	flag.Parse()
	var total int64
	b := &book{ids: make(map[tile]int)}
	for _, sub := range []string{"quotes", "jay/quotes"} {
		for i := 0; i < 366; i++ {
			file := filepath.Join(*source, sub, fmt.Sprintf("%d.png", i))
			log.SetPrefix(file + ": ")
			f, err := os.Open(file)
			check(err)
			st, err := f.Stat()
			check(err)
			total += st.Size()
			raw, err := png.Decode(f)
			check(err)
			check(f.Close())
			img, ok := raw.(*image.NRGBA)
			if !ok {
				log.Fatalf("unrecognized source image %T", raw)
			}
			b.add(img)
		}
	}
	log.SetPrefix("")
	data := b.encode()
	manifest, err := json.Marshal(b.catalog)
	check(err)
	check(os.MkdirAll(*output, 0755))
	check(os.WriteFile(filepath.Join(*output, "atlas.bin"), data, 0644))
	check(os.WriteFile(filepath.Join(*output, "map.json"), manifest, 0644))
	fmt.Printf("%d pages, %d unique tiles, %d inks. %d -> %d bytes\n", len(b.Pages), len(b.Tiles), len(b.Inks), total, len(data)+len(manifest))
}
