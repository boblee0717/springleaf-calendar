package main

import (
	"context"
	"errors"
	"time"
)

// One serial worker per process. The app can request the explicitly selected
// desktop page and a different preview, while the .scr requests today only.
// All UI decisions and state transitions stay on the window thread.
type artResult struct {
	key  artRequest
	page *dib
	err  error
}
type artLoader struct {
	library *gallery
	active  artRequest
	stop    context.CancelFunc
	done    chan artResult
	failed  map[string]time.Time
}

func newArtLoader(root string) artLoader {
	g, err := openGallery(root)
	if err != nil {
		// The text and date layers are independent of the artwork catalog.
		// Fail closed: no catalog means no trusted cached or remote pictures.
		g = &gallery{}
	}
	return artLoader{library: g}
}
func (l *artLoader) close() {
	if l.stop != nil {
		l.stop()
	}
}
func (l *artLoader) canFetch(id string) bool {
	_, listed := l.library.Items[id]
	return listed && l.library.dir != ""
}
func (g *gallery) fullPage(ctx context.Context, key artRequest) (*dib, error) {
	if !key.valid() {
		return nil, errors.New("无效的日期或插画")
	}
	img, err := g.fetch(ctx, key.Art)
	if err != nil {
		return nil, err
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	date, _ := time.Parse(time.DateOnly, key.Date)
	page, err := composePage(date, key.Theme, img)
	if err != nil {
		return nil, err
	}
	return makeDIB(page), nil
}

func includesRequest(wanted []artRequest, key artRequest) bool {
	for _, request := range wanted {
		if request == key {
			return true
		}
	}
	return false
}

// Called by the window timer and on page changes. Never wait here for HTTP,
// locks, decoding, rendering, or completion of an obsolete request.
func (l *artLoader) poll(now time.Time, wanted ...artRequest) *artResult {
	if l.done != nil {
		select {
		case result := <-l.done:
			l.stop()
			l.stop, l.done, l.active = nil, nil, artRequest{}
			if !includesRequest(wanted, result.key) || errors.Is(result.err, context.Canceled) {
				break
			}
			if result.err != nil {
				l.delay(result.key.Art, now)
			} else {
				delete(l.failed, result.key.Art)
				return &result
			}
		default:
			if !includesRequest(wanted, l.active) {
				l.stop()
			}
			return nil
		}
	}
	for _, key := range wanted {
		if !l.canFetch(key.Art) || !key.valid() || now.Before(l.failed[key.Art]) {
			continue
		}
		ctx, cancel := context.WithCancel(context.Background())
		out := make(chan artResult, 1)
		l.active, l.stop, l.done = key, cancel, out
		g := l.library
		go func() {
			page, err := g.fullPage(ctx, key)
			out <- artResult{key: key, page: page, err: err}
		}()
		break
	}
	return nil
}

func (l *artLoader) delay(id string, now time.Time) {
	if l.failed == nil {
		l.failed = make(map[string]time.Time)
	}
	l.failed[id] = now.Add(time.Minute)
}

func (l *artLoader) note(key artRequest) string {
	if key.Art == "" {
		return ""
	}
	if !l.canFetch(key.Art) {
		return "插画暂不可用，已保留当天日期和文字"
	}
	if key == l.active {
		return "正在下载插画，暂用本地配图"
	}
	if _, failed := l.failed[key.Art]; failed {
		return "暂用本地配图，稍后自动重试"
	}
	return "暂用本地配图，等待下载"
}
