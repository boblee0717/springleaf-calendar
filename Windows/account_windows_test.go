package main

import (
	"image"
	"testing"
)

func TestAccountWindowLayout(t *testing.T) {
	code, err := accountCode()
	if err != nil || code.w != code.h || code.w%accountModules != 0 {
		t.Fatal("invalid embedded code", err)
	}
	if accountTitle != "BobLee 的流水账" || accountHint != "微信扫一扫，关注公众号" {
		t.Fatal("wrong account label")
	}
	var area, update, exit image.Rectangle
	for _, c := range widgets {
		rect := image.Rect(c.x, c.y, c.x+c.w, c.y+c.h)
		switch c.id {
		case idAccount:
			area = rect
		case idUpdate:
			update = rect
		case idExit:
			exit = rect
		}
	}
	if area.Empty() || update.Empty() || exit.Empty() || area.Overlaps(update) || area.Overlaps(exit) || area.Min.Y < heroH {
		t.Fatal("account button not separated from update, exit or calendar")
	}
	for _, screen := range []image.Rectangle{image.Rect(0, 0, 1024, 560), image.Rect(0, 0, 1920, 1040), image.Rect(-3840, 15, 0, 2100)} {
		for dpi := 72; dpi <= 288; dpi++ {
			owner := screen.Inset(50)
			frame := image.Pt(16, 48)
			r, scale := accountPlacement(owner, screen, frame, dpi)
			q := accountWindow{dpi: scale}
			qr := q.codeRect()
			if !r.In(screen) || qr.Dx() != qr.Dy() || qr.Dx()%accountModules != 0 || qr.Dx() < 255 || qr.Min.Y <= q.px(76) || qr.Max.Y >= q.px(432) || qr.Min.X < 0 || qr.Max.X > q.px(accountWidth) {
				t.Fatalf("screen %v dpi %d window %v code %v", screen, dpi, r, qr)
			}
		}
	}
}
