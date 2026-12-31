package main

import (
	"context"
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

type updateUI struct {
	platform, dir, day string
	original           updateHash
	candidate          updateRelease
	done               <-chan updateOutcome
	cancel             context.CancelFunc
	manual, installing bool
}

func currentPlatform() string {
	// RtlGetVersion reports the real kernel version on Win7, 10 and 11.
	var version [69]uint32 // RTL_OSVERSIONINFOW
	version[0] = uint32(unsafe.Sizeof(version))
	proc := winDLL("ntdll.dll").NewProc("RtlGetVersion")
	if proc.Find() != nil {
		return ""
	}
	if rc, _, _ := proc.Call(uintptr(unsafe.Pointer(&version))); rc != 0 {
		return ""
	}
	return updatePlatform(runtime.GOARCH, updateLegacy, version[1], version[2])
}

func (a *application) initUpdates() {
	u := &a.updates
	u.dir = filepath.Join(a.dir, "Updates")
	u.platform = currentPlatform()
	if u.platform == "" {
		a.updateMessage("此系统暂不支持自动更新", "检查更新", false)
		return
	}
	// Record the original executable before an update is offered. A moved or
	// externally replaced application is never overwritten by this process.
	u.original, _ = fileIdentity(exePath)
	r := loadReminder(u.dir, today())
	u.day = r.Day
	switch r.Latest {
	case "":
		a.updateMessage("", "检查更新", true)
	case appVersion:
		a.updateMessage("已是最新版本", "检查更新", true)
	default:
		a.updateMessage("发现新版本 "+r.Latest, "查看更新…", true)
	}
	a.pollUpdates()
}

func (a *application) updateMessage(note, button string, enabled bool) {
	line := "当前版本 " + appVersion
	if note != "" {
		line += "   ·   " + note
	}
	a.text(idUpdateInfo, line)
	a.text(idUpdate, button)
	a.enable(idUpdate, enabled)
}

func (a *application) startCheck(manual bool) {
	u := &a.updates
	if u.done != nil || u.platform == "" {
		return
	}
	u.manual = manual
	u.day = today().Format(time.DateOnly)
	u.candidate = updateRelease{}
	a.updateMessage("正在检查新版本…", "检查中…", false)
	ctx, cancel := context.WithTimeout(context.Background(), 50*time.Second)
	out := make(chan updateOutcome, 1)
	u.done, u.cancel = out, cancel
	platform, dir, date := u.platform, u.dir, u.day
	go func() {
		defer cancel()
		release, err := checkRelease(ctx, platform)
		// A reminder is cosmetic. Only the freshly authenticated manifest can
		// authorize a download. A read-only settings directory still permits checks.
		_ = (updateReminder{date, release.Version}).persist(dir)
		out <- updateOutcome{release: release, err: err}
	}()
}

func (a *application) offerUpdate() {
	u := &a.updates
	if u.done != nil || u.platform == "" {
		return
	}
	rel := u.candidate
	if rel.Version == "" {
		a.startCheck(true)
		return
	}
	if cmp, e := compareVersions(rel.Version, appVersion); e != nil || cmp <= 0 {
		return
	}
	question := fmt.Sprintf("当前版本 %s    →    新版本 %s    ·    %.1f MB\n\n%s\n\n现在下载、安装并重启「朝夕画历」吗？\n将保留设置，并同步更新本程序安装的同版本屏保。", appVersion, rel.Version, float64(rel.Size)/1e6, rel.Notes)
	if dialog(a.hwnd, question, 0x124) != 6 {
		return
	} // MB_YESNO with No selected
	ctx, cancel := context.WithTimeout(context.Background(), 6*time.Minute)
	out := make(chan updateOutcome, 1)
	u.done, u.cancel, u.installing = out, cancel, true
	a.updateMessage("正在下载并验证 "+rel.Version+"，请稍候…", "更新中…", false)
	a.enable(idExit, false)
	a.enable(idInstall, false)
	original, platform, dir, scr := u.original, u.platform, u.dir, saverFile(a.dir)
	go func() {
		defer cancel()
		archive, code, err := stageDownload(ctx, dir, platform, rel)
		if err != nil {
			out <- updateOutcome{release: rel, err: err}
			return
		}
		// MoveFileW refuses to replace any already existing destination.
		move := func(from, to string) error { return syscall.MoveFile(wide(from), wide(to)) }
		if original == (updateHash{}) {
			err = errors.New("无法确认当前程序的身份")
		} else if err = ctx.Err(); err == nil {
			err = replaceApplication(exePath, scr, original, code, move, func() error { return restartUpdated(rel.Version) })
		}
		if err != nil {
			out <- updateOutcome{release: rel, err: err, archive: archive}
			return
		}
		os.Remove(archive)
		os.Remove(filepath.Dir(archive))
		out <- updateOutcome{release: rel, installed: true}
	}()
}

func (a *application) pollUpdates() {
	u := &a.updates
	if a.busy || u.platform == "" {
		return
	}
	if u.done == nil {
		if u.day != today().Format(time.DateOnly) {
			a.startCheck(false)
		}
		return
	}
	var result updateOutcome
	select {
	case result = <-u.done:
	default:
		return
	}
	a.busy = true
	defer func() { a.busy = false }()
	u.done = nil
	u.cancel()
	u.cancel = nil
	if result.installed {
		// The replacement has initialized its window and confirmed its version.
		user.NewProc("DestroyWindow").Call(a.hwnd)
		return
	}
	if u.installing {
		u.installing = false
		a.enable(idExit, true)
		a.enable(idInstall, true)
		a.updateMessage("更新未完成，仍在使用原版本", "重新检查", true)
		u.candidate = updateRelease{}
		message := "下载或校验失败，未安装更新。\n\n" + result.err.Error()
		if result.archive != "" {
			message = "无法自动安装更新。请退出程序，解压已验证的安装包并手动替换应用。\n\n" + result.archive + "\n\n" + result.err.Error()
			// This directory is unique and contains only the verified archive.
			shell.NewProc("ShellExecuteW").Call(a.hwnd, uintptr(unsafe.Pointer(wide("open"))), uintptr(unsafe.Pointer(wide(filepath.Dir(result.archive)))), 0, 0, 1)
		}
		dialog(a.hwnd, message, 0x30)
		return
	}
	if result.err != nil {
		a.updateMessage("未能检查更新，可稍后重试", "检查更新", true)
		if u.manual {
			dialog(a.hwnd, "检查更新失败。\n\n"+result.err.Error(), 0x30)
		}
		return
	}
	r := result.release
	if r.Version == appVersion {
		a.updateMessage("已是最新版本", "检查更新", true)
		return
	}
	u.candidate = r
	a.updateMessage(fmt.Sprintf("新版本 %s   ·   %.1f MB", r.Version, float64(r.Size)/1e6), "查看更新…", true)
	if visible, _, _ := user.NewProc("IsWindowVisible").Call(a.hwnd); u.manual && visible != 0 {
		a.offerUpdate()
	}
}

// The replacement starts from its final path, with the old app still available
// for rollback. The only handover parameter is a mode: no filenames or commands.
const handoverFlag = "--after-springleaf-update"

func updateChild() bool {
	if len(os.Args) != 2 || os.Args[1] != handoverFlag || !strings.EqualFold(filepath.Ext(exePath), ".exe") {
		return false
	}
	in, e1 := os.Stdin.Stat()
	out, e2 := os.Stdout.Stat()
	return e1 == nil && e2 == nil && in.Mode()&os.ModeNamedPipe != 0 && out.Mode()&os.ModeNamedPipe != 0
}

// Child reports readiness after window creation but before touching desktop
// preferences. If the parent exits or rejects it, this instance exits quietly.
func confirmStartup() bool {
	if _, err := io.WriteString(os.Stdout, "READY "+appVersion+"\n"); err != nil {
		return false
	}
	ack := make(chan bool, 1)
	go func() {
		var token [2]byte
		_, err := io.ReadFull(os.Stdin, token[:])
		ack <- err == nil && string(token[:]) == "OK"
	}()
	select {
	case ok := <-ack:
		return ok
	case <-time.After(30 * time.Second):
		return false
	}
}

func restartUpdated(version string) error {
	child := exec.Command(exePath, handoverFlag)
	child.Dir = filepath.Dir(exePath)
	stdin, err := child.StdinPipe()
	if err != nil {
		return err
	}
	defer stdin.Close()
	stdout, err := child.StdoutPipe()
	if err != nil {
		return err
	}
	defer stdout.Close()
	if err = child.Start(); err != nil {
		return err
	}
	ready := make(chan bool, 1)
	go func() {
		want := "READY " + version + "\n"
		raw := make([]byte, len(want))
		_, e := io.ReadFull(stdout, raw)
		ready <- e == nil && string(raw) == want
	}()
	select {
	case ok := <-ready:
		if ok {
			if _, e := io.WriteString(stdin, "OK"); e == nil {
				_ = child.Process.Release()
				return nil
			}
		}
	case <-time.After(25 * time.Second):
	}
	stdin.Close() // the child's approval pipe closes before rollback
	stdout.Close()
	stopped := make(chan struct{})
	go func() { _ = child.Wait(); close(stopped) }()
	select {
	case <-stopped:
	case <-time.After(2 * time.Second):
	}
	return errors.New("新版未能启动或版本号不符")
}
