//go:build !go1.21

package main

// Go 1.20 is the last native Windows 7 toolchain.
func min(a, b int) int {
	if a < b {
		return a
	}
	return b
}

func max(a, b int) int {
	if a > b {
		return a
	}
	return b
}
