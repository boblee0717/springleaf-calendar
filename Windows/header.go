package main

import (
	"bytes"
	_ "embed"
	"encoding/json"
	"fmt"
	"image"
	"image/color"
	"image/draw"
	"image/png"
	"strconv"
	"sync"
	"time"
)

// The independently tinted parts were rendered by Tools/Header.swift.
//
//go:embed data/header/mask.png
var headerPNG []byte

//go:embed data/header/index.json
var headerIndex []byte

//go:embed data/header/lunar.bin
var lunarTable []byte

type dateMasks struct {
	Frames map[string][4]int
	Left   []int
	alpha  *image.Alpha
}

var readDateMasks = sync.OnceValues(func() (*dateMasks, error) {
	var h dateMasks
	if err := json.Unmarshal(headerIndex, &h); err != nil {
		return nil, err
	}
	img, err := png.Decode(bytes.NewReader(headerPNG))
	if err != nil {
		return nil, err
	}
	gray, ok := img.(*image.Gray)
	if !ok || len(h.Left) != 32 || len(lunarTable) != 2*29220 {
		return nil, fmt.Errorf("日期素材格式错误")
	}
	h.alpha = &image.Alpha{Pix: gray.Pix, Stride: gray.Stride, Rect: gray.Rect}
	return &h, nil
})

// Use the local civil date. Reconstructing midnight in UTC avoids DST offsets
// and avoids changing the calendar date for users east or west of China.
func headerMoon(t time.Time) string {
	y, m, d := t.Date()
	if y < 2020 || y >= 2100 {
		return ""
	}
	day := time.Date(y, m, d, 0, 0, 0, 0, time.UTC)
	epoch := time.Date(2020, 1, 1, 0, 0, 0, 0, time.UTC)
	i := int(day.Sub(epoch)/(24*time.Hour)) * 2
	return fmt.Sprintf("moon%d-%d", lunarTable[i], lunarTable[i+1])
}

func drawHeader(dst *image.RGBA, date time.Time, ink, accent, body, paper color.RGBA) error {
	masks, err := readDateMasks()
	if err != nil {
		return err
	}
	put := func(key string, x, y int, tint color.RGBA) {
		if err != nil {
			return
		}
		r, ok := masks.Frames[key]
		if !ok {
			err = fmt.Errorf("缺少日期图层 %q", key)
			return
		}
		draw.DrawMask(dst, image.Rect(x, y, x+r[2], y+r[3]), image.NewUniform(tint), image.Point{}, masks.alpha, image.Pt(r[0], r[1]), draw.Over)
	}
	y, m, d := date.Date()
	left := masks.Left[d]
	mid := left + 255
	put("day"+strconv.Itoa(d), 254, 138, ink)
	put("stamp", left-4, 158, accent)
	put("month"+strconv.Itoa(int(m)), left-4, 158, paper)
	put("week"+strconv.Itoa(int(date.Weekday())), mid-130, 225, accent)
	if y >= 2020 && y < 2100 {
		put("year"+strconv.Itoa(y), mid-130, 162, body)
		put(headerMoon(date), mid-130, 321, body)
	} else {
		// Outside the lunar table, draw the true Gregorian year only.
		if y < 1 || y > 9999 {
			return fmt.Errorf("不支持公元 %d 年", y)
		}
		s := strconv.Itoa(y)
		for i, c := range s {
			put("digit"+string(c), mid-len(s)*16+32*i, 162, body)
		}
	}
	return err
}
