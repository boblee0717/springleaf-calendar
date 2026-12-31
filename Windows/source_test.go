package main

import (
	"encoding/json"
	"os"
	"testing"
	"time"
)

// Compare against the dated source master, independent of the Windows packer.
func TestDatedSourceParity(t *testing.T) {
	for kind, file := range map[string]string{choiceMao: "quotes", choiceJay: "songs"} {
		data, err := os.ReadFile("../Resources/" + file + ".json")
		if err != nil {
			t.Fatal(err)
		}
		var master []struct{ Date, URL string }
		if err := json.Unmarshal(data, &master); err != nil {
			t.Fatal(err)
		}
		if len(master) != 366 {
			t.Fatalf("got %d records, want 366", len(master))
		}
		for _, offset := range []int{-11, 8, 14} {
			zone := time.FixedZone("local", offset*3600)
			day := time.Date(2026, 12, 31, 0, 0, 0, 0, zone)
			for _, v := range master {
				if day.Format(time.DateOnly) != v.Date || !validArticle(v.URL) {
					t.Fatalf("bad source date or URL: %s", v.Date)
				}
				next := day.AddDate(0, 0, 1)
				for _, at := range []time.Time{day, next.Add(-time.Second)} {
					got := themedSource(at, kind)
					if got != v.URL {
						t.Fatalf("source mismatch for %v, got %q, expected %q", at, got, v.URL)
					}
				}
				day = next
			}
		}
	}

}
