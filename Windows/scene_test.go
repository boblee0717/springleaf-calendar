package main

import (
	"context"
	"io/fs"
	"os"
	"testing"
	"time"
)

// The executable contains the first 32 dated pages from each theme, with
// repeated JPEGs deduplicated. The remaining 347 JPEGs stay on the gallery ref.
func TestGalleryContents(t *testing.T) {
	g, err := offlineGallery()
	if err != nil {
		t.Fatal(err)
	}
	first, all := map[string]bool{}, map[string]bool{}
	for _, theme := range []string{choiceMao, choiceJay} {
		rows, err := calendarFor(theme)
		if err != nil {
			t.Fatal(err)
		}
		hashes := map[string]bool{}
		for i, row := range rows {
			item, exists := g.Items[row.Art]
			if !exists {
				t.Fatalf("%s missing %s", theme, row.Art)
			}
			all[row.Art] = true
			if i < 32 {
				first[row.Art] = true
			}
			if i > 0 && theme == choiceJay {
				if hashes[item.SHA256] {
					t.Fatalf("repeated painting %s", row.Art)
				}
				hashes[item.SHA256] = true
			}
			match := false
			for _, starter := range rows[:32] {
				if sameTone(starter, row) {
					match = true
					break
				}
			}
			if !match {
				t.Fatalf("no fallback for %s", row.Art)
			}
		}
	}
	files, err := fs.ReadDir(g.starter, ".")
	if err != nil || len(files) != len(first) || len(first) != 48 || len(all) != len(g.Items) || len(all) != 395 {
		t.Fatalf("package mismatch: %v first=%d packaged=%d all=%d total=%d", err, len(first), len(files), len(all), len(g.Items))
	}
	for id := range first {
		if _, err := g.local(id); err != nil {
			t.Fatal(id, err)
		}
	}
	t.Logf("validated %d bundled pictures, %d total", len(files), len(g.Items))
}

// Opt-in only. Tests on clean checkouts and CI never require the internet.
func TestLiveArtwork(t *testing.T) {
	id := os.Getenv("LEAF_LIVE_ART")
	if id == "" {
		t.Skip("set LEAF_LIVE_ART to one unbundled ID for a real HTTPS request")
	}
	g, err := openGallery(t.TempDir())
	if err != nil {
		t.Fatal(err)
	}
	if _, ok := g.Items[id]; !ok {
		t.Fatal("unknown artwork ID", id)
	}
	if _, err := fs.Stat(g.starter, id+".jpg"); err == nil {
		t.Fatal("choose a non-bundled ID")
	}
	if _, err := g.fetch(context.Background(), id); err != nil {
		t.Fatal(err)
	}
	if _, err := g.local(id); err != nil {
		t.Fatal("cache readback", err)
	}
	t.Log("PASS live and cached", g.BaseURL+id+".jpg", g.Items[id].Bytes, "bytes", g.Items[id].SHA256, time.Now().UTC())
}
