//go:build windows && win7

package main

const uiFont = "Microsoft YaHei"

// The Windows 7 shell does not implement IDesktopWallpaper. Use the Unicode
// SystemParametersInfo API and do not change the user's wallpaper style.
func initWallpaper(d *desktop) func() {
	d.get, d.set = getWallpaper, setWallpaper
	return func() {}
}
