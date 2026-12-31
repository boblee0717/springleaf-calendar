package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// Offline packaging gate: LEAF_VERIFY_WINDOWS_PACKAGES=all go test -count=1
// -run '^TestUpdateBundles$' . No program is launched and no files are replaced.
func TestUpdateBundles(t *testing.T) {
	which := os.Getenv("LEAF_VERIFY_WINDOWS_PACKAGES")
	if which == "" {
		t.Skip("set LEAF_VERIFY_WINDOWS_PACKAGES to all or comma-separated platform IDs")
	}
	ids := strings.Split(which, ",")
	if which == "all" {
		ids = []string{"windows-x64", "windows-x86", "windows-arm64", "win7-x64", "win7-x86"}
	}
	for _, platform := range ids {
		t.Run(platform, func(t *testing.T) {
			file, ok := releaseFiles[platform]
			if !ok {
				t.Fatal("unknown platform", platform)
			}
			payload, err := os.ReadFile(filepath.Join("dist", file))
			if err != nil {
				t.Fatal(err)
			}
			if len(payload) == 0 || len(payload) > maxPackageBytes {
				t.Fatal("invalid ZIP length")
			}
			exe, err := extractRelease(payload, platform, appVersion)
			if err != nil {
				t.Fatalf("%s version %s: %v", file, appVersion, err)
			}
			for other := range releaseFiles {
				if platform != other && checkReleasePE(exe, other, appVersion) == nil {
					t.Fatalf("%s accepted as %s", platform, other)
				}
			}
			t.Logf("%s version %s, ZIP %d bytes, program %d bytes", file, appVersion, len(payload), len(exe))
		})
	}
}
