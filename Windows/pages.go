package main

import (
	"embed"
	"encoding/json"
	"fmt"
	"image"
	"image/color"
	"image/draw"
	"time"
)

//go:embed data/starter/*.jpg data/gallery.json data/pages.json data/jay/pages.json
var paintings embed.FS

type calendarRow struct {
	Art    string
	Key    string
	URL    string
	Colors [5]uint32
}

var loadCalendar = loadOnce(func() ([]calendarRow, error) { return readCalendar("data/pages.json") })
var loadSongs = loadOnce(func() ([]calendarRow, error) { return readCalendar("data/jay/pages.json") })

func readCalendar(filename string) ([]calendarRow, error) {
	b, err := paintings.ReadFile(filename)
	if err != nil {
		return nil, err
	}
	var rows []calendarRow
	if err = json.Unmarshal(b, &rows); err != nil {
		return nil, err
	}
	if len(rows) != 366 {
		return nil, fmt.Errorf("每日画历数据不完整")
	}
	return rows, nil
}
func calendarFor(theme string) ([]calendarRow, error) {
	switch theme {
	case choiceJay:
		return loadSongs()
	case choiceMao:
		return loadCalendar()
	default:
		return nil, fmt.Errorf("未知主题")
	}
}

func dayNumber(d time.Time) int {
	y, m, n := d.Date()
	epoch := time.Date(2026, 12, 31, 0, 0, 0, 0, time.UTC)
	day := (time.Date(y, m, n, 0, 0, 0, 0, time.UTC).Unix() - epoch.Unix()) / 86400
	return int((day%366 + 366) % 366)
}
func pageSource(d time.Time) string { return themedSource(d, choiceMao) }
func themedSource(d time.Time, theme string) string {
	pages, err := calendarFor(theme)
	if err != nil {
		return ""
	}
	return pages[dayNumber(d)].URL
}
func shade(n uint32) color.RGBA {
	return color.RGBA{R: byte(n >> 16), G: byte(n >> 8), B: byte(n), A: 255}
}

type artRequest struct {
	Date  string `json:"date"`
	Theme string `json:"theme"`
	Art   string `json:"art"`
}

func (r artRequest) valid() bool {
	if r.Art == "" {
		return false
	}
	day, e := time.Parse(time.DateOnly, r.Date)
	rows, err := calendarFor(r.Theme)
	return e == nil && err == nil && rows[dayNumber(day)].Art == r.Art
}
func composePage(date time.Time, theme string, backdrop image.Image) (image.Image, error) {
	rows, err := calendarFor(theme)
	if err != nil {
		return nil, err
	}
	index := dayNumber(date)
	excerpt, err := loadText(theme, index)
	if err != nil {
		return nil, err
	}
	// A uniform paper fallback has unbounded dimensions. Use the same canvas
	// as a verified illustration for every page.
	page := image.NewRGBA(image.Rect(0, 0, 2560, 1440))
	draw.Draw(page, page.Bounds(), backdrop, image.Point{}, draw.Src)
	colors := rows[index].Colors
	if err = drawHeader(page, date, shade(colors[0]), shade(colors[1]), shade(colors[2]), shade(colors[3])); err != nil {
		return nil, err
	}
	draw.Draw(page, excerpt.Bounds().Add(image.Pt(238, 395)), excerpt, image.Point{}, draw.Over)
	return page, nil
}

// This path never contacts a server. The application explicitly schedules
// outstanding artwork after displaying the page, including the day's own text.
func (g *gallery) localPage(date time.Time, theme string) (image.Image, artRequest, error) {
	var missing artRequest
	pages, err := calendarFor(theme)
	if err != nil {
		return nil, missing, err
	}
	index := dayNumber(date)
	row := pages[index]
	img, err := g.local(row.Art)
	if err != nil {
		missing = artRequest{date.Format(time.DateOnly), theme, row.Art}
		img, err = g.substitute(pages, index)
		if err != nil {
			return nil, missing, err
		}
	}
	page, err := composePage(date, theme, img)
	return page, missing, err
}
func (g *gallery) localFrame(date time.Time, theme string) (*dib, error) {
	img, missing, err := g.localPage(date, theme)
	if err != nil {
		return nil, err
	}
	frame := makeDIB(img)
	frame.missing = missing
	return frame, nil
}

func loadPage(date time.Time) (image.Image, error) { return loadThemedPage(date, choiceMao) }
func loadThemedPage(date time.Time, theme string) (image.Image, error) {
	g, err := offlineGallery()
	if err != nil {
		return nil, err
	}
	img, _, err := g.localPage(date, theme)
	return img, err
}
