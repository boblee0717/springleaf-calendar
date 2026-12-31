package main

import (
	"context"
	"crypto/ed25519"
	"encoding/base64"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// Opt-in release checks use the same parser, embedded trust anchor, checksums
// and OS/CPU gates as the application. Never launch the downloaded executable.
func TestPublishedRelease(t *testing.T) {
	dir := os.Getenv("LEAF_RELEASE_DIR")
	live := os.Getenv("LEAF_LIVE_FEED") == "1"
	if dir == "" && !live {
		t.Skip("set LEAF_RELEASE_DIR or LEAF_LIVE_FEED=1")
	}
	key, e := base64.StdEncoding.DecodeString(strings.TrimSpace(releasePublicKey))
	if e != nil || len(key) != ed25519.PublicKeySize {
		t.Fatal("public key")
	}
	var data []byte
	if live {
		ctx, cancel := context.WithTimeout(context.Background(), 45*time.Second)
		defer cancel()
		data, e = releaseGET(ctx, releaseClient(30*time.Second), releaseManifest, maxManifestBytes)
	} else {
		data, e = os.ReadFile(filepath.Join(dir, "update.json"))
	}
	if e != nil {
		t.Fatal(e)
	}
	for platform, file := range releaseFiles {
		r, err := parseSignedRelease(data, platform, key)
		if err != nil || r.File != file || r.Version == "" {
			t.Fatal(platform, r.File, err)
		}
		if dir != "" {
			b, e := os.ReadFile(filepath.Join(dir, file))
			if e != nil {
				t.Fatal(e)
			}
			if e = checkPackage(b, r); e != nil {
				t.Fatal(e)
			}
			if _, e = extractRelease(b, platform, r.Version); e != nil {
				t.Fatal(e)
			}
		}
		t.Log(platform, r.Version, r.File, r.Size)
	}
}
