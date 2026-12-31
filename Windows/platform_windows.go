package main

import (
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

var (
	kernel      = syscall.NewLazyDLL("kernel32.dll")
	systemDir   = getSystemDir()
	user        = winDLL("user32.dll")
	gdi         = winDLL("gdi32.dll")
	shell       = winDLL("shell32.dll")
	advapi      = winDLL("advapi32.dll")
	comctl      = winDLL("comctl32.dll")
	saveDialog  = winDLL("comdlg32.dll")
	params      = user.NewProc("SystemParametersInfoW")
	sendMessage = user.NewProc("SendMessageW")
	exePath     string
)

func getSystemDir() string {
	var path [32768]uint16
	n, _, _ := kernel.NewProc("GetSystemDirectoryW").Call(uintptr(unsafe.Pointer(&path[0])), uintptr(len(path)))
	if n == 0 || n >= uintptr(len(path)) {
		return filepath.Join(os.Getenv("SystemRoot"), "System32")
	}
	return syscall.UTF16ToString(path[:n])
}
func winDLL(name string) *syscall.LazyDLL { return syscall.NewLazyDLL(filepath.Join(systemDir, name)) }
func wide(s string) *uint16               { p, _ := syscall.UTF16PtrFromString(s); return p }
func apiErr(action string, err error) error {
	if err == nil || err == syscall.Errno(0) {
		return fmt.Errorf("%s失败", action)
	}
	return fmt.Errorf("%s失败。%w", action, err)
}

// Windows 7 supplies system DPI through GDI. GetDpiForWindow is optional.
func windowDPI(hwnd uintptr) int {
	if proc := user.NewProc("GetDpiForWindow"); proc.Find() == nil {
		if dpi, _, _ := proc.Call(hwnd); dpi != 0 {
			return int(dpi)
		}
	}
	if dc, _, _ := user.NewProc("GetDC").Call(0); dc != 0 {
		defer user.NewProc("ReleaseDC").Call(0, dc)
		if dpi, _, _ := gdi.NewProc("GetDeviceCaps").Call(dc, 88); dpi != 0 {
			return int(dpi)
		} // LOGPIXELSX
	}
	return 96
}

func (d *dib) draw(dc uintptr, x, y, w, h int) {
	if d == nil || len(d.data) == 0 || w <= 0 || h <= 0 {
		return
	}
	header := d.info()
	old, _, _ := gdi.NewProc("SetStretchBltMode").Call(dc, 4) // HALFTONE
	gdi.NewProc("SetBrushOrgEx").Call(dc, 0, 0, 0)
	gdi.NewProc("StretchDIBits").Call(dc, uintptr(x), uintptr(y), uintptr(w), uintptr(h), 0, 0, uintptr(d.w), uintptr(d.h),
		uintptr(unsafe.Pointer(&d.data[0])), uintptr(unsafe.Pointer(&header[0])), 0, 0x00cc0020)
	if old != 0 {
		gdi.NewProc("SetStretchBltMode").Call(dc, old)
	}
}

func getWallpaper() (string, error) {
	var path [32768]uint16
	ok, _, e := params.Call(0x0073, uintptr(len(path)), uintptr(unsafe.Pointer(&path[0])), 0) // SPI_GETDESKWALLPAPER
	if ok == 0 {
		return "", apiErr("读取当前墙纸", e)
	}
	return syscall.UTF16ToString(path[:]), nil
}

func setWallpaper(path string) error {
	ok, _, e := params.Call(0x0014, 0, uintptr(unsafe.Pointer(wide(path))), 3) // SPI_SETDESKWALLPAPER, persist and broadcast
	if ok == 0 {
		return apiErr("设置墙纸", e)
	}
	return nil
}

const (
	loginPath = `Software\Microsoft\Windows\CurrentVersion\Run`
	loginName = "SpringLeafDailyCalendar"
)

func stringValue(subkey, name string) (string, error) {
	var k syscall.Handle
	err := syscall.RegOpenKeyEx(syscall.HKEY_CURRENT_USER, wide(subkey), 0, syscall.KEY_QUERY_VALUE, &k)
	if err == syscall.ERROR_FILE_NOT_FOUND {
		return "", nil
	}
	if err != nil {
		return "", err
	}
	defer syscall.RegCloseKey(k)
	var value [32768]uint16
	length := uint32(len(value) * 2)
	var kind uint32
	err = syscall.RegQueryValueEx(k, wide(name), nil, &kind, (*byte)(unsafe.Pointer(&value[0])), &length)
	if err == syscall.ERROR_FILE_NOT_FOUND {
		return "", nil
	}
	if err != nil {
		return "", err
	}
	if kind != syscall.REG_SZ {
		return "", errors.New("系统设置的类型不符")
	}
	return syscall.UTF16ToString(value[:]), nil
}

func loginCommand() string { return `"` + exePath + `" --autostart` }
func loginActive() (bool, error) {
	command, err := stringValue(loginPath, loginName)
	return strings.EqualFold(command, loginCommand()), err
}

// Only invoked from a user click. Read the selected value back after changes.
func changeLogin(enable bool) error {
	old, err := stringValue(loginPath, loginName)
	if err != nil {
		return err
	}
	if old != "" && !strings.EqualFold(old, loginCommand()) {
		return errors.New("其他安装目录已登记登录项，请在原目录取消后重试")
	}
	if (old != "") == enable {
		return nil
	}
	var k syscall.Handle
	r, _, _ := advapi.NewProc("RegCreateKeyExW").Call(syscall.HKEY_CURRENT_USER, uintptr(unsafe.Pointer(wide(loginPath))),
		0, 0, 0, syscall.KEY_SET_VALUE, 0, uintptr(unsafe.Pointer(&k)), 0)
	if r != 0 {
		return syscall.Errno(r)
	}
	defer syscall.RegCloseKey(k)
	if enable {
		command, err := syscall.UTF16FromString(loginCommand())
		if err != nil {
			return err
		}
		if len(command) > 260 {
			return errors.New("程序路径过长，请把应用移到更短的路径后重试")
		}
		r, _, _ = advapi.NewProc("RegSetValueExW").Call(uintptr(k), uintptr(unsafe.Pointer(wide(loginName))), 0, syscall.REG_SZ,
			uintptr(unsafe.Pointer(&command[0])), uintptr(len(command)*2))
	} else {
		r, _, _ = advapi.NewProc("RegDeleteValueW").Call(uintptr(k), uintptr(unsafe.Pointer(wide(loginName))))
	}
	if r != 0 {
		return syscall.Errno(r)
	}
	enabled, err := loginActive()
	if err != nil {
		return err
	}
	if enabled != enable {
		return errors.New("登录项状态未确认，请在 Windows 的启动应用中检查")
	}
	return nil
}

func launch(path string, args ...string) error {
	cmd := exec.Command(path, args...)
	cmd.Dir = filepath.Dir(path)
	if err := cmd.Start(); err != nil {
		return err
	}
	return cmd.Process.Release()
}
func showSaverSettings() error {
	return launch(filepath.Join(systemDir, "control.exe"), "desk.cpl,screensaver,@screensaver")
}
func saverFile(dir string) string { return filepath.Join(dir, title+".scr") }
func installSaver(dir string) error {
	// The screen saver is a self-contained copy. Moving or deleting the unpacked
	// application won't break the installed saver. Do not write to System32.
	if err := os.MkdirAll(dir, 0700); err != nil {
		return err
	}
	path := saverFile(dir)
	if err := saveAtomic(path, func(w io.Writer) error {
		src, err := os.Open(exePath)
		if err != nil {
			return err
		}
		defer src.Close()
		_, err = io.Copy(w, src)
		return err
	}); err != nil {
		return err
	}
	info, err := os.Stat(path)
	if err != nil {
		return err
	}
	original, err := os.Stat(exePath)
	if err != nil {
		return err
	}
	if info.Size() == 0 || info.Size() != original.Size() {
		return errors.New("未能完整复制屏幕保护程序")
	}
	// Invoke the documented hook in Display Control Panel. The user can inspect
	// and confirm the choice there. Do not change lock, password or idle policy.
	return launch(filepath.Join(systemDir, "rundll32.exe"), "desk.cpl,InstallScreenSaver", path)
}

type localClock struct{ Year, Month, DayOfWeek, Day, Hour, Minute, Second, Millisecond uint16 }

func clockFor(t time.Time) localClock {
	return localClock{Year: uint16(t.Year()), Month: uint16(t.Month()), Day: uint16(t.Day())}
}
func (s localClock) date() time.Time {
	return time.Date(int(s.Year), time.Month(s.Month), int(s.Day), 12, 0, 0, 0, time.Local)
}
func today() time.Time {
	var now localClock
	kernel.NewProc("GetLocalTime").Call(uintptr(unsafe.Pointer(&now)))
	return now.date()
}

type openFileName struct {
	Size                               uint32
	Owner, Instance                    uintptr
	Filter, CustomFilter               *uint16
	MaxCustomFilter, FilterIndex       uint32
	File                               *uint16
	MaxFile                            uint32
	FileTitle                          *uint16
	MaxFileTitle                       uint32
	InitialDir, Title                  *uint16
	Flags                              uint32
	FileOffset, FileExtension          uint16
	DefExt                             *uint16
	CustData, Hook, Template, Reserved uintptr
	ReservedWord, FlagsEx              uint32
}

func savePath(owner uintptr, day time.Time) (string, error) {
	var path [32768]uint16
	initial, _ := syscall.UTF16FromString(title + "-" + day.Format(time.DateOnly) + ".png")
	copy(path[:], initial)
	desc, _ := syscall.UTF16FromString("PNG 图片 (*.png)")
	ext, _ := syscall.UTF16FromString("*.png")
	filter := append(append(desc, ext...), 0)
	cfg := openFileName{Owner: owner, File: &path[0], MaxFile: uint32(len(path)), Filter: &filter[0], FilterIndex: 1,
		Title: wide("导出画历"), DefExt: wide("png"), Flags: 0x80000 | 0x800 | 0x8 | 0x2}
	cfg.Size = uint32(unsafe.Sizeof(cfg))
	r, _, _ := saveDialog.NewProc("GetSaveFileNameW").Call(uintptr(unsafe.Pointer(&cfg)))
	runtime.KeepAlive(cfg)
	if r == 0 {
		code, _, _ := saveDialog.NewProc("CommDlgExtendedError").Call()
		if code != 0 {
			return "", fmt.Errorf("保存对话框错误 %d", code)
		}
		return "", nil
	}
	file := syscall.UTF16ToString(path[:])
	if !strings.EqualFold(filepath.Ext(file), ".png") {
		return "", errors.New("请选择 .png 文件名")
	}
	return file, nil
}
