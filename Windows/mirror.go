package main

import (
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

// A configured mirror is an HTTPS origin, never a URL template. A source
// failing authentication or integrity checks does not disable GitHub.
var mirrorPattern = regexp.MustCompile(`^https://([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}/?$`)

func parseMirror(text string) string {
	s := strings.ToLower(strings.TrimSpace(strings.TrimPrefix(text, "\ufeff")))
	if !mirrorPattern.MatchString(s) {
		return ""
	}
	s = strings.TrimSuffix(s, "/")
	if len(s) > len("https://")+253 {
		return ""
	}
	return s
}
func mirrorOrigin() string {
	dir, err := settingsDir()
	if err != nil {
		return ""
	}
	path := filepath.Join(dir, "mirror.txt")
	st, err := os.Lstat(path)
	if err != nil || !st.Mode().IsRegular() || st.Size() > 1024 {
		return ""
	}
	b, err := os.ReadFile(path)
	if err != nil {
		return ""
	}
	return parseMirror(string(b))
}
