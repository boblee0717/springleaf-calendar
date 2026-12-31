//go:build windows && !win7

package main

import (
	"errors"
	"fmt"
	"syscall"
	"unsafe"
)

const uiFont = "Microsoft YaHei UI"

// IDesktopWallpaper exposes the original file path and image fitting mode,
// unlike SPI_GETDESKWALLPAPER, which may return the shell's transcoded cache.
// The UI owns the COM apartment. Each operation obtains a fresh shell proxy
// so restarting Explorer does not leave a dead proxy registered in the app.
var ole = winDLL("ole32.dll")
var wallpaperClass = syscall.GUID{Data1: 0xc2cf3110, Data2: 0x460e, Data3: 0x4fc1, Data4: [8]byte{0xb9, 0xd0, 0x8a, 0x1c, 0x0c, 0x9c, 0xc4, 0xbd}}
var wallpaperID = syscall.GUID{Data1: 0xb92b56a9, Data2: 0x8b55, Data3: 0x4e14, Data4: [8]byte{0x9a, 0x89, 0x01, 0x99, 0xbb, 0xb6, 0xf9, 0x3b}}

type wallpaperTable struct {
	QueryInterface, AddRef, Release                                   uintptr
	SetWallpaper, GetWallpaper                                        uintptr
	GetMonitorDevicePathAt, GetMonitorDevicePathCount, GetMonitorRECT uintptr
	SetBackgroundColor, GetBackgroundColor                            uintptr
	SetPosition, GetPosition                                          uintptr
}
type wallpaperObject struct{ v *wallpaperTable }

func wallpaperAPI() (*wallpaperObject, error) {
	var proxy *wallpaperObject
	hr, _, _ := ole.NewProc("CoCreateInstance").Call(uintptr(unsafe.Pointer(&wallpaperClass)), 0, 0x17, uintptr(unsafe.Pointer(&wallpaperID)), uintptr(unsafe.Pointer(&proxy)))
	if int32(hr) < 0 || proxy == nil {
		return nil, fmt.Errorf("无法连接 Windows 桌面，错误码 0x%08x", uint32(hr))
	}
	return proxy, nil
}
func (obj *wallpaperObject) release() { syscall.SyscallN(obj.v.Release, uintptr(unsafe.Pointer(obj))) }

func initWallpaper(d *desktop) func() {
	hr, _, _ := ole.NewProc("CoInitializeEx").Call(0, 2)
	if int32(hr) < 0 {
		return func() {}
	}
	if obj, e := wallpaperAPI(); e == nil {
		obj.release()
		d.set = applyWallpaper
		d.get = currentWallpaper
		d.position = getPosition
		d.setPosition = changePosition
	}
	return func() { ole.NewProc("CoUninitialize").Call() }
}

func currentWallpaper() (string, error) {
	obj, err := wallpaperAPI()
	if err != nil {
		return "", err
	}
	defer obj.release()
	var path *uint16
	hr, _, _ := syscall.SyscallN(obj.v.GetWallpaper, uintptr(unsafe.Pointer(obj)), 0, uintptr(unsafe.Pointer(&path)))
	if path != nil {
		defer ole.NewProc("CoTaskMemFree").Call(uintptr(unsafe.Pointer(path)))
	}
	if int32(hr) < 0 {
		return "", fmt.Errorf("无法读取当前墙纸，错误码 0x%08x", uint32(hr))
	}
	// S_FALSE indicates a slideshow or different wallpapers on multiple displays.
	if hr != 0 || path == nil {
		return "", nil
	}
	n, _, _ := kernel.NewProc("lstrlenW").Call(uintptr(unsafe.Pointer(path)))
	if n > 32767 {
		return "", errors.New("墙纸文件路径过长")
	}
	return syscall.UTF16ToString(unsafe.Slice(path, int(n))), nil
}
func applyWallpaper(path string) error {
	obj, err := wallpaperAPI()
	if err != nil {
		return err
	}
	defer obj.release()
	hr, _, _ := syscall.SyscallN(obj.v.SetWallpaper, uintptr(unsafe.Pointer(obj)), 0, uintptr(unsafe.Pointer(wide(path))))
	if int32(hr) < 0 {
		return fmt.Errorf("无法设置墙纸，错误码 0x%08x", uint32(hr))
	}
	return nil
}
func getPosition() (uint32, error) {
	obj, err := wallpaperAPI()
	if err != nil {
		return 0, err
	}
	defer obj.release()
	var pos uint32
	hr, _, _ := syscall.SyscallN(obj.v.GetPosition, uintptr(unsafe.Pointer(obj)), uintptr(unsafe.Pointer(&pos)))
	if int32(hr) < 0 {
		return 0, fmt.Errorf("无法读取墙纸适配模式，错误码 0x%08x", uint32(hr))
	}
	return pos, nil
}
func changePosition(pos uint32) error {
	if current, err := getPosition(); err == nil && current == pos {
		return nil
	}
	obj, err := wallpaperAPI()
	if err != nil {
		return err
	}
	defer obj.release()
	hr, _, _ := syscall.SyscallN(obj.v.SetPosition, uintptr(unsafe.Pointer(obj)), uintptr(pos))
	if int32(hr) < 0 {
		return fmt.Errorf("无法调整墙纸适配模式，错误码 0x%08x", uint32(hr))
	}
	if current, err := getPosition(); err != nil || current != pos {
		return errors.New("墙纸适配模式未确认，请检查系统个性化设置")
	}
	return nil
}
