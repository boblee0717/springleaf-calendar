package main

import (
	"context"
	"net/http"
	"strings"
	"testing"
)

func TestMirror(t *testing.T) {
	for _, bad := range []string{"http://mirror.example.org", "https://token@mirror.example.org", "https://mirror.example.org/x", "https://host.example?q=1", "https://127.0.0.1"} {
		if parseMirror(bad) != "" {
			t.Fatal("invalid origin allowed", bad)
		}
	}
	for _, corrupt := range []bool{false, true} {
		g, key, data := fixture(t)
		g.mirror = parseMirror("https://mirror.example.org/\n")
		calls := 0
		g.client.Transport = fakeTransport(func(r *http.Request) (*http.Response, error) {
			calls++
			switch calls {
			case 1:
				if r.URL.Hostname() != "mirror.example.org" || !strings.HasPrefix(r.URL.Path, "/art/") || !strings.HasSuffix(r.URL.Path, "/"+key.Art+".jpg") {
					t.Fatal(r.URL)
				}
				if corrupt {
					return answer(make([]byte, len(data)))
				}
			case 2:
				if r.URL.String() != g.BaseURL+key.Art+".jpg" {
					t.Fatal(r.URL)
				}
			default:
				t.Fatal("unexpected download")
			}
			return answer(data)
		})
		if _, e := g.fetch(context.Background(), key.Art); e != nil || corrupt != (calls == 2) || calls == 0 {
			t.Fatal(calls, e)
		}
	}
}
