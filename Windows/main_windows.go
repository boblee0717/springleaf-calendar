package main

import (
	"errors"
	"fmt"
	"image"
	"image/png"
	"io"
	"os"
	"path/filepath"
	"runtime"
	"syscall"
	"time"
	"unsafe"
)

func dialog(owner uintptr, message string, style uintptr) uintptr {
	result, _, _ := user.NewProc("MessageBoxW").Call(owner, uintptr(unsafe.Pointer(wide(message))), uintptr(unsafe.Pointer(wide(title))), style)
	return result
}

func main() {
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	var err error
	exePath, err = os.Executable()
	if err != nil {
		dialog(0, err.Error(), 16)
		return
	}
	handover := updateChild()
	mode, owner := parseMode(exePath, os.Args[1:])
	if handover {
		mode = interactive
	}
	switch mode {
	case fullScreen, preview:
		err = runSaver(owner)
		// Never block the control panel preview or the idle desktop with a modal error.
		if err != nil {
			os.Exit(1)
		}
		return
	case configure:
		dir, _ := settingsDir()
		selected := themeName(savedTheme(dir, choiceMao))
		dialog(owner, "当前主题为「"+selected+"」。屏保每天自动换页。\n\n打开「朝夕画历.exe」即可切换「毛泽东语录」和「周杰伦」。等待时间及恢复时的登录选项请在 Windows 屏幕保护程序设置中调整。", 64)
		return
	case invalid:
		return
	}
	if err := openApp(mode == login, handover); err != nil && !handover {
		dialog(0, err.Error(), 16)
	}
}

const (
	className    = "SpringLeafCalendarWindow.v2"
	trayCallback = 0x8001
	showCalendar = 0x8002
	dayFormat    = time.DateOnly
	idPrev       = 101 + iota
	idDate
	idNext
	idToday
	idSave
	idPreview
	idApply
	idDaily
	idLogin
	idRestore
	idInstall
	idSettings
	idSource
	idStatus
	idExit
	idOpen
	idThemeLabel
	idMao
	idJay
	idArtStatus
	idUpdate
	idUpdateInfo
	idAccount
)

type application struct {
	desktop
	loader                              artLoader
	updates                             updateUI
	account                             accountWindow
	hwnd, instance, icon, font, taskbar uintptr
	tray, reflecting, busy              bool
	ready, minimized, returnToday       bool
	controls                            map[int]uintptr
	scale                               int
	now, day                            time.Time
	page                                *dib
	attempts, checks                    int
	retryAt                             time.Time
}

func (a *application) text(id int, s string) {
	if hwnd := a.controls[id]; hwnd != 0 {
		user.NewProc("SetWindowTextW").Call(hwnd, uintptr(unsafe.Pointer(wide(s))))
	}
}
func (a *application) status(note string) { a.text(idStatus, note) }
func (a *application) fail(err error) {
	if err == nil {
		return
	}
	if errors.Is(err, pendingWallpaper) {
		a.status(err.Error())
		return
	}
	a.status("操作未完成，请检查设置。")
	visible, _, _ := user.NewProc("IsWindowVisible").Call(a.hwnd)
	if visible != 0 {
		dialog(a.hwnd, err.Error(), 0x30)
	}
}
func (a *application) enable(id int, b bool) {
	v := uintptr(0)
	if b {
		v = 1
	}
	user.NewProc("EnableWindow").Call(a.controls[id], v)
}
func (a *application) ticked(id int) bool {
	state, _, _ := sendMessage.Call(a.controls[id], 0x00f0, 0, 0)
	return state == 1
}
func (a *application) check(id int, checked bool) {
	v := uintptr(0)
	if checked {
		v = 1
	}
	sendMessage.Call(a.controls[id], 0x00f1, v, 0)
}

func (a *application) reflect() {
	a.reflecting = true
	defer func() { a.reflecting = false }()
	a.check(idDaily, a.Daily)
	a.check(idMao, a.Theme == choiceMao)
	a.check(idJay, a.Theme == choiceJay)
	enabled, err := loginActive()
	a.enable(idLogin, err == nil)
	a.check(idLogin, enabled)
	a.enable(idRestore, a.Original != "")
	a.enable(idToday, !a.day.Equal(a.now))
	a.enable(idSave, a.page != nil)
	a.enable(idApply, a.page != nil && a.settingsErr == nil)
	a.enable(idDaily, a.settingsErr == nil)
	a.text(idSource, sourceLabel(a.Theme))
	a.enable(idSource, validArticle(themedSource(a.day, a.Theme)))
	// The date is a display of the selected page. Reading the system date
	// and advancing the wallpaper never requires a common-control DLL.
	if a.controls[idDate] != 0 {
		a.text(idDate, a.day.Format("2006 年 01 月 02 日"))
	} else {
		user.NewProc("SetWindowTextW").Call(a.hwnd, uintptr(unsafe.Pointer(wide(title+" · "+a.day.Format(dayFormat)))))
	}
	installed, _ := stringValue(`Control Panel\Desktop`, "SCRNSAVE.EXE")
	if samePath(installed, saverFile(a.dir)) {
		a.text(idInstall, "更新屏保…")
	} else {
		a.text(idInstall, "安装屏保…")
	}
}

// Receiving a completion never changes the selected date. A late preview
// cannot replace either a newer preview or the separately selected desktop.
func (a *application) refreshArtwork() {
	if a.busy || a.page == nil {
		return
	}
	a.busy = true
	defer func() { a.busy = false }()
	todayKey := today()
	if !todayKey.Equal(a.now) {
		return
	} // updateClock will advance the day first.
	preview, wallpaper := a.page.missing, a.wantedArt(todayKey)
	if result := a.loader.poll(time.Now(), preview, wallpaper); result != nil {
		if result.key == preview && result.key.Date == a.day.Format(dayFormat) && result.key.Theme == a.Theme {
			a.page = result.page
			user.NewProc("InvalidateRect").Call(a.hwnd, 0, 0)
		}
		if result.key == wallpaper {
			if err := a.promote(todayKey, result); err != nil {
				a.status("原图已下载，桌面更新尚未确认。" + err.Error())
				a.loader.delay(result.key.Art, time.Now())
			}
		}
	}
	note := a.loader.note(a.page.missing)
	if note == "" {
		note = a.loader.note(a.wantedArt(todayKey))
	}
	a.text(idArtStatus, note)
}

func (a *application) selectTheme(theme string) error {
	frame, err := a.changeTheme(theme, a.day, a.now, a.loader.library.localFrame)
	if frame == nil {
		if err == nil {
			a.updateDaily(a.now)
		}
		return err
	}
	a.page = frame
	a.attempts, a.checks = 0, 0
	a.retryAt = time.Time{}
	user.NewProc("InvalidateRect").Call(a.hwnd, 0, 0)
	if err != nil {
		return err
	}
	if a.settingsErr != nil {
		a.status(settingsWarning)
	} else if a.Daily {
		a.status("已切换到「" + themeName(a.Theme) + "」，桌面与屏保使用今天的画历。")
	} else {
		a.status("已切换到「" + themeName(a.Theme) + "」，屏保同步使用此主题。桌面保持不变。")
	}
	return nil
}
func (a *application) browse(day time.Time, force bool) error {
	defer a.reflect()
	if !force && day.Equal(a.day) && a.page != nil {
		return nil
	}
	frame, err := a.loader.library.localFrame(day, a.Theme)
	if err != nil {
		return err
	}
	a.day = day
	a.page = frame
	user.NewProc("InvalidateRect").Call(a.hwnd, 0, 0)
	if a.settingsErr != nil {
		a.status(settingsWarning)
	} else if !day.Equal(a.now) {
		a.status("正在预览 " + day.Format(dayFormat) + "，翻页不会更改当前墙纸。")
	} else if a.Daily {
		a.status("每日桌面已开启，关闭窗口后在通知区域运行。")
	} else {
		a.status("仅预览。开启每日桌面后，系统会在午夜自动换页。")
	}
	return nil
}

const settingsWarning = "无法读取设置，已保留原文件。当前仅预览，修复设置后请重启。"

// Read the clock before page actions as well as on timers. A theme
// switch just after midnight must not make yesterday the new preview.
func (a *application) syncPage(day time.Time) error {
	changed := !day.Equal(a.now)
	if changed {
		a.attempts, a.checks = 0, 0
		a.retryAt = time.Time{}
	}
	if changed || a.page == nil || (a.returnToday && !day.Equal(a.day)) {
		previous := a.now
		a.now = day
		if err := a.browse(day, true); err != nil {
			a.now = previous
			return err
		}
	}
	a.returnToday = false
	return nil
}

func (a *application) followToday() {
	// Preserve a wake or clock change received during a modal operation.
	a.returnToday = true
	a.updateClock()
}

func (a *application) updateClock() {
	a.updateAt(today())
}

// Refresh from the local civil day on startup, a timer, clock changes and resume.
// Never use the preview page as the clock for the daily wallpaper.
func (a *application) updateAt(day time.Time) {
	if a.busy || a.updates.installing {
		return
	}
	a.busy = true
	defer func() { a.busy = false }()
	if err := a.syncPage(day); err != nil {
		a.status("换页失败，稍后自动重试。")
		return
	}
	a.updateDaily(day)
}

func (a *application) updateDaily(day time.Time) {
	if a.Pending && a.checks < 3 && a.LastDay == day.Format(dayFormat) {
		a.checks++
		if a.verifyWallpaper(a.LastFile) == nil {
			s := a.settings
			s.Pending = false
			if err := a.save(s); err == nil {
				a.status("已确认桌面墙纸。")
			}
		} else {
			a.status(pendingWallpaper.Error())
		}
	}
	if !a.Daily || a.LastDay == day.Format(dayFormat) {
		return
	}
	if a.attempts >= 3 || time.Now().Before(a.retryAt) {
		return
	}
	page := a.page
	if page == nil || !day.Equal(a.day) {
		frame, err := a.loader.library.localFrame(day, a.Theme)
		if err != nil {
			a.status("画历暂时不可用，稍后自动重试。")
			return
		}
		page = frame
	}
	if err := a.apply(day, page, true); err != nil {
		a.attempts++
		a.retryAt = time.Now().Add(time.Duration(a.attempts*a.attempts) * time.Minute)
		if a.LastDay == day.Format(dayFormat) {
			a.status(err.Error())
		} else if a.attempts == 3 {
			a.status("今日更新失败，请用「设为墙纸」重试。" + err.Error())
		} else {
			a.status("未能更新桌面，稍后自动重试。" + err.Error())
		}
	} else {
		a.status("桌面已更新到 " + day.Format(dayFormat) + "。")
	}
	a.reflect()
}
func (a *application) export() error {
	path, err := savePath(a.hwnd, a.day)
	if err != nil || path == "" {
		return err
	}
	img, missing, err := a.loader.library.localPage(a.day, a.Theme)
	if err != nil {
		return err
	}
	if err := saveAtomic(path, func(w io.Writer) error { return png.Encode(w, img) }); err != nil {
		return err
	}
	if missing.Art != "" {
		a.status("已导出当天文字与临时本地配图。待原图加载后可重新导出。")
	} else {
		a.status("画历已导出到 " + path)
	}
	return nil
}
func (a *application) command(id int) error {
	if a.busy || a.reflecting || a.updates.installing {
		return nil
	}
	if a.account.hwnd != 0 && id != idExit {
		user.NewProc("SetForegroundWindow").Call(a.account.hwnd)
		return nil
	}
	if a.settingsErr != nil && (id == idDaily || id == idApply || id == idRestore) {
		return a.settingsErr
	}
	switch id {
	case idOpen:
		a.show()
		return nil
	case idToday:
		a.followToday()
		return nil
	}
	a.busy = true
	defer func() { a.busy = false }()
	if id != idExit {
		defer a.reflect()
	}
	switch id {
	case idMao, idJay, idPrev, idNext, idSave, idSource, idApply:
		if err := a.syncPage(today()); err != nil {
			return err
		}
	}
	switch id {
	case idAccount:
		return a.openAccount()
	case idUpdate:
		a.offerUpdate()
	case idMao:
		return a.selectTheme(choiceMao)
	case idJay:
		return a.selectTheme(choiceJay)
	case idPrev:
		return a.browse(a.day.AddDate(0, 0, -1), false)
	case idNext:
		return a.browse(a.day.AddDate(0, 0, 1), false)
	case idSave:
		return a.export()
	case idSource:
		source := themedSource(a.day, a.Theme)
		if !validArticle(source) {
			return errors.New("今天没有可访问的链接")
		}
		result, _, _ := shell.NewProc("ShellExecuteW").Call(a.hwnd, uintptr(unsafe.Pointer(wide("open"))), uintptr(unsafe.Pointer(wide(source))), 0, 0, 1)
		if result <= 32 {
			return fmt.Errorf("未能打开默认浏览器，错误码 %d", result)
		}
	case idApply:
		a.checks = 0
		// A deliberate one-time selection is kept through the current day.
		if err := a.apply(a.now, a.page, a.Daily); err != nil {
			return err
		}
		a.status("已将 " + a.day.Format(dayFormat) + " 的画历设为墙纸。")
	case idDaily:
		a.attempts, a.checks = 0, 0
		a.retryAt = time.Time{}
		if a.ticked(idDaily) {
			a.returnToday = true
			if err := a.syncPage(today()); err != nil {
				return err
			}
			if err := a.apply(a.now, a.page, true); err != nil {
				return err
			}
			a.status("已应用今天的画历。关闭窗口后，请保留通知区域的程序。")
		} else {
			if err := a.pause(); err != nil {
				return err
			}
			a.status("已暂停自动换页，保留当前墙纸。")
		}
	case idLogin:
		on := a.ticked(idLogin)
		if err := changeLogin(on); err != nil {
			return err
		}
		if on {
			a.status("已登记当前账户的登录项，请保留应用所在目录。")
		} else {
			a.status("已取消登录启动。")
		}
	case idRestore:
		if err := a.restore(); err != nil {
			return err
		}
		a.status("已还原静态墙纸并暂停换页。")
	case idInstall:
		if dialog(a.hwnd, "将「朝夕画历」装入当前用户目录，设为屏保并打开系统设置？\n\n等待时间和登录选项由你在系统设置中选择。", 0x124) != 6 {
			return nil
		}
		if err := installSaver(a.dir); err != nil {
			return err
		}
		a.status("请在 Windows 屏幕保护程序设置中确认预览、等待时间与选项。")
	case idSettings:
		return showSaverSettings()
	case idPreview:
		return launch(exePath, "/s")
	case idExit:
		user.NewProc("DestroyWindow").Call(a.hwnd)
	}
	return nil
}
func (a *application) show() {
	if a.account.hwnd != 0 {
		user.NewProc("SetForegroundWindow").Call(a.account.hwnd)
		return
	}
	// Opening a hidden window starts at the current local date, even if
	// the user had previously browsed another day before minimizing it.
	if a.ready {
		a.followToday()
	}
	user.NewProc("ShowWindow").Call(a.hwnd, 9)
	user.NewProc("SetForegroundWindow").Call(a.hwnd)
}

type control struct {
	id         int
	x, y, w, h int
	text       string
	kind       string
	style      uintptr
}

const (
	formW = 800
	formH = 696
	heroH = 450
)

var widgets = []control{
	{idThemeLabel, 20, 462, 55, 33, "主题", "STATIC", 0x280},
	{idMao, 83, 462, 151, 33, " 毛泽东语录", "BUTTON", 0x20009}, // WS_GROUP | BS_AUTORADIOBUTTON
	{idJay, 240, 462, 130, 33, " 周杰伦", "BUTTON", 9},
	{idArtStatus, 367, 462, 288, 33, "", "STATIC", 0x280},
	{idSource, 665, 462, 117, 33, "语录出处", "BUTTON", 0x20000},
	{idPrev, 18, 507, 70, 33, "前一天", "BUTTON", 0},
	{idDate, 96, 507, 161, 33, "", "STATIC", 0x0201},
	{idNext, 265, 507, 70, 33, "后一天", "BUTTON", 0},
	{idToday, 343, 507, 65, 33, "今天", "BUTTON", 0},
	{idSave, 461, 507, 93, 33, "导出图片…", "BUTTON", 0},
	{idPreview, 562, 507, 95, 33, "预览屏保", "BUTTON", 0},
	{idApply, 665, 507, 117, 33, "设为墙纸", "BUTTON", 0},
	{idDaily, 20, 559, 162, 31, " 每日自动更新桌面", "BUTTON", 3},
	{idLogin, 205, 559, 145, 31, " 登录时启动", "BUTTON", 3},
	{idRestore, 461, 558, 93, 33, "还原墙纸", "BUTTON", 0},
	{idInstall, 562, 558, 95, 33, "安装屏保…", "BUTTON", 0},
	{idSettings, 665, 558, 117, 33, "屏保设置…", "BUTTON", 0},
	{idUpdateInfo, 20, 602, 395, 33, "当前版本 " + appVersion, "STATIC", 0x280},
	{idAccount, 425, 602, 112, 33, "关注公众号", "BUTTON", 0},
	{idUpdate, 545, 602, 112, 33, "检查更新", "BUTTON", 0},
	{idExit, 665, 602, 117, 33, "退出程序", "BUTTON", 0},
	{idStatus, 20, 646, 762, 42, "", "STATIC", 0x80},
}

func (a *application) px(x int) int { return (x*a.scale + 48) / 96 }
func (a *application) createControls() error {
	for _, c := range widgets {
		style := uintptr(0x50000000) | c.style // WS_CHILD | WS_VISIBLE
		if c.kind != "STATIC" {
			style |= 0x10000
		}
		hwnd, _, e := user.NewProc("CreateWindowExW").Call(0, uintptr(unsafe.Pointer(wide(c.kind))), uintptr(unsafe.Pointer(wide(c.text))), style,
			0, 0, 1, 1, a.hwnd, uintptr(c.id), a.instance, 0)
		if hwnd == 0 {
			if c.kind == "STATIC" {
				// Labels are optional. The rendered page has its own date.
				continue
			}
			return apiErr(fmt.Sprintf("创建控件 %d", c.id), e)
		}
		a.controls[c.id] = hwnd
	}
	return nil
}
func (a *application) size(dpi int, first bool) {
	var work saverRect
	r, _, _ := params.Call(0x30, 0, uintptr(unsafe.Pointer(&work)), 0)
	if r == 0 {
		work = saverRect{0, 0, 1024, 768}
	}
	ww, hh := int(work.right-work.left), int(work.bottom-work.top)
	a.scale = max(60, min(dpi, min((ww-24)*96/formW, (hh-56)*96/formH)))
	var outer, inner saverRect
	user.NewProc("GetWindowRect").Call(a.hwnd, uintptr(unsafe.Pointer(&outer)))
	user.NewProc("GetClientRect").Call(a.hwnd, uintptr(unsafe.Pointer(&inner)))
	w := a.px(formW) + int(outer.right-outer.left-inner.right)
	h := a.px(formH) + int(outer.bottom-outer.top-inner.bottom)
	left, top := int(outer.left), int(outer.top)
	if first {
		left = int(work.left) + (ww-w)/2
		top = int(work.top) + (hh-h)/2
	}
	user.NewProc("SetWindowPos").Call(a.hwnd, 0, uintptr(left), uintptr(top), uintptr(w), uintptr(h), 0x14)
	old := a.font
	a.font, _, _ = gdi.NewProc("CreateFontW").Call(uintptr(-a.px(15)), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 5, 0, uintptr(unsafe.Pointer(wide(uiFont))))
	for _, c := range widgets {
		hwnd := a.controls[c.id]
		if hwnd == 0 {
			continue
		}
		sendMessage.Call(hwnd, 0x30, a.font, 1)
		user.NewProc("MoveWindow").Call(hwnd, uintptr(a.px(c.x)), uintptr(a.px(c.y)), uintptr(a.px(c.w)), uintptr(a.px(c.h)), 1)
	}
	if old != 0 {
		gdi.NewProc("DeleteObject").Call(old)
	}
	user.NewProc("InvalidateRect").Call(a.hwnd, 0, 1)
}
func (a *application) paint(hwnd uintptr) {
	var ps saverPaint
	dc, _, _ := user.NewProc("BeginPaint").Call(hwnd, uintptr(unsafe.Pointer(&ps)))
	defer user.NewProc("EndPaint").Call(hwnd, uintptr(unsafe.Pointer(&ps)))
	if dc != 0 && a.page != nil {
		a.page.draw(dc, 0, 0, a.px(formW), a.px(heroH))
	}
}

type trayInfo struct {
	Size                uint32
	Window              uintptr
	ID, Flags, Callback uint32
	Icon                uintptr
	Tip                 [128]uint16
	State, StateMask    uint32
	Info                [256]uint16
	Version             uint32
	Title               [64]uint16
	InfoFlags           uint32
	GUID                [16]byte
	Balloon             uintptr
}

func (a *application) notify(add bool) {
	cfg := trayInfo{Window: a.hwnd, ID: 1, Flags: 7, Callback: trayCallback, Icon: a.icon}
	cfg.Size = uint32(unsafe.Sizeof(cfg))
	tooltip, _ := syscall.UTF16FromString(title)
	copy(cfg.Tip[:], tooltip)
	action := uintptr(0)
	if !add {
		action = 2
	}
	ok, _, _ := shell.NewProc("Shell_NotifyIconW").Call(action, uintptr(unsafe.Pointer(&cfg)))
	a.tray = add && ok != 0
}
func (a *application) popup() {
	var p saverPoint
	user.NewProc("GetCursorPos").Call(uintptr(unsafe.Pointer(&p)))
	menu, _, _ := user.NewProc("CreatePopupMenu").Call()
	if menu == 0 {
		a.show()
		return
	}
	defer user.NewProc("DestroyMenu").Call(menu)
	for _, item := range []struct {
		id   int
		name string
	}{{idOpen, "打开朝夕画历"}, {idPreview, "预览屏保"}, {idSettings, "屏保设置…"}, {idExit, "退出程序"}} {
		user.NewProc("AppendMenuW").Call(menu, 0, uintptr(item.id), uintptr(unsafe.Pointer(wide(item.name))))
	}
	user.NewProc("SetForegroundWindow").Call(a.hwnd)
	choice, _, _ := user.NewProc("TrackPopupMenu").Call(menu, 0x102, uintptr(p.x), uintptr(p.y), 0, a.hwnd, 0)
	user.NewProc("PostMessageW").Call(a.hwnd, 0, 0, 0)
	if choice != 0 {
		a.fail(a.command(int(choice)))
	}
}

// PBT_APMRESUMECRITICAL, PBT_APMRESUMESUSPEND, PBT_APMRESUMEAUTOMATIC.
func isResumeEvent(wp uintptr) bool {
	return wp == 6 || wp == 7 || wp == 18
}

func (a *application) proc(hwnd, msg, wp, lp uintptr) uintptr {
	switch msg {
	case 0x0002: // WM_DESTROY
		a.ready = false
		if a.tray {
			a.notify(false)
		}
		if a.font != 0 {
			gdi.NewProc("DeleteObject").Call(a.font)
		}
		user.NewProc("PostQuitMessage").Call(0)
		return 0
	case 0x0005: // WM_SIZE
		restored := a.minimized && wp == 0
		a.minimized = wp == 1
		if a.ready && restored {
			a.followToday()
		}
	case 0x000f:
		a.paint(hwnd)
		return 0
	case 0x0010:
		if a.updates.installing {
			return 0
		}
		if a.Daily {
			if a.tray {
				user.NewProc("ShowWindow").Call(hwnd, 0)
			} else {
				user.NewProc("ShowWindow").Call(hwnd, 6)
			}
		} else {
			user.NewProc("DestroyWindow").Call(hwnd)
		}
		return 0
	case 0x0111:
		if wp>>16 == 0 {
			a.fail(a.command(int(wp & 0xffff)))
			if a.controls[idExit] != 0 && int(wp&0xffff) != idExit && !a.updates.installing {
				a.refreshArtwork()
			}
		}
		return 0
	case 0x02e0:
		if a.ready {
			a.size(int(wp&0xffff), false)
		}
		return 0
	case 0x001e, 0x0113, 0x0218: // WM_TIMECHANGE, WM_TIMER, WM_POWERBROADCAST
		if a.ready {
			if msg == 0x0218 && !isResumeEvent(wp) {
				return 1
			}
			if msg != 0x0113 {
				a.returnToday = true
			}
			if a.account.hwnd == 0 {
				a.pollUpdates()
			}
			if a.updates.installing {
				return 1
			}
			if a.returnToday || wp == 1 {
				a.updateClock()
			}
			a.refreshArtwork()
		}
		return 1
	case 0x001c:
		if wp != 0 && !a.busy && a.ready {
			a.updateClock()
			a.reflect()
		}
	case trayCallback:
		switch lp {
		case 0x202, 0x203:
			a.show()
		case 0x205:
			a.popup()
		}
		return 0
	case showCalendar:
		a.show()
		return 0
	default:
		if msg != 0 && msg == a.taskbar {
			a.notify(true)
			if !a.tray {
				a.show()
			}
			return 0
		}
	}
	v, _, _ := user.NewProc("DefWindowProcW").Call(hwnd, msg, wp, lp)
	return v
}

func openApp(background, handover bool) error {
	class := wide(className)
	existing, _, _ := user.NewProc("FindWindowW").Call(uintptr(unsafe.Pointer(class)), 0)
	if existing != 0 && !handover {
		if !background {
			user.NewProc("PostMessageW").Call(existing, showCalendar, 0, 0)
		}
		return nil
	}
	dir, err := settingsDir()
	if err != nil {
		return err
	}
	a := &application{controls: make(map[int]uintptr), scale: 96}
	a.dir = dir
	a.loader = newArtLoader(filepath.Join(dir, "art"))
	defer a.loader.close()
	a.get = getWallpaper
	a.set = setWallpaper
	// Reuse the same monitor enumeration callback for all daily updates.
	displays := &saverView{}
	a.displaySize = func() image.Point {
		if !displays.layout() {
			return image.Point{}
		}
		return desktopSize(displays.screens)
	}
	release := initWallpaper(&a.desktop)
	defer release()
	// Unreadable settings put the desktop in read-only preview mode.
	if err := a.load(); err != nil {
		background = false
	}
	if err := a.createMainWindow(class); err != nil {
		return err
	}
	hwnd := a.hwnd
	// Both timers poll for artwork. If Windows allows only one, it can
	// still handle both jobs.
	timer := user.NewProc("SetTimer")
	if ok, _, _ := timer.Call(hwnd, 1, 10000, 0); ok != 0 {
		timer.Call(hwnd, 2, 700, 0)
	} else if ok, _, e := timer.Call(hwnd, 1, 700, 0); ok == 0 {
		return apiErr("启动换页计时器", e)
	}
	if handover && !confirmStartup() {
		return nil
	}
	a.notify(true)
	if !background || !a.tray {
		a.show()
	}
	a.updateClock()
	a.refreshArtwork()
	a.initUpdates()
	defer func() {
		if a.updates.cancel != nil {
			a.updates.cancel()
		}
	}()
	get := user.NewProc("GetMessageW")
	translate := user.NewProc("TranslateMessage")
	dispatch := user.NewProc("DispatchMessageW")
	isDialog := user.NewProc("IsDialogMessageW")
	var msg saverMsg
	for {
		ret, _, e := get.Call(uintptr(unsafe.Pointer(&msg)), 0, 0, 0)
		if int32(ret) == -1 {
			return apiErr("读取窗口消息", e)
		}
		if ret == 0 {
			return nil
		}
		if h := a.account.hwnd; h != 0 && (msg.hwnd == h || msg.hwnd == a.account.closeButton) {
			if msg.message == 0x100 && (msg.wp == 0x1b || msg.wp == 0x0d) {
				sendMessage.Call(h, 0x0010, 0, 0)
				continue
			}
			if ok, _, _ := isDialog.Call(h, uintptr(unsafe.Pointer(&msg))); ok != 0 {
				continue
			}
			translate.Call(uintptr(unsafe.Pointer(&msg)))
			dispatch.Call(uintptr(unsafe.Pointer(&msg)))
			continue
		}
		if msg.message == 0x100 && msg.hwnd != a.controls[idMao] && msg.hwnd != a.controls[idJay] && (msg.wp == 0x25 || msg.wp == 0x27) {
			if msg.wp == 0x25 {
				a.fail(a.command(idPrev))
			} else {
				a.fail(a.command(idNext))
			}
			a.refreshArtwork()
			continue
		}
		if ok, _, _ := isDialog.Call(hwnd, uintptr(unsafe.Pointer(&msg))); ok != 0 {
			continue
		}
		translate.Call(uintptr(unsafe.Pointer(&msg)))
		dispatch.Call(uintptr(unsafe.Pointer(&msg)))
	}
}

// Keep creating the window and reading today independent of all optional services.
func (a *application) createMainWindow(class *uint16) error {
	a.instance, _, _ = kernel.NewProc("GetModuleHandleW").Call(0)
	a.icon, _, _ = user.NewProc("LoadIconW").Call(a.instance, 1)
	if a.icon == 0 {
		a.icon, _, _ = user.NewProc("LoadIconW").Call(0, 32512)
	}
	a.taskbar, _, _ = user.NewProc("RegisterWindowMessageW").Call(uintptr(unsafe.Pointer(wide("TaskbarCreated"))))
	cursor, _, _ := user.NewProc("LoadCursorW").Call(0, 32512)
	wc := saverClass{callback: syscall.NewCallback(a.proc), name: class, instance: a.instance, icon: a.icon, cursor: cursor, background: 16}
	if ok, _, e := user.NewProc("RegisterClassW").Call(uintptr(unsafe.Pointer(&wc))); ok == 0 {
		return apiErr("注册窗口", e)
	}
	hwnd, _, e := user.NewProc("CreateWindowExW").Call(0, uintptr(unsafe.Pointer(class)), uintptr(unsafe.Pointer(wide(title))),
		0x02ca0000, 0, 0, formW, formH, 0, 0, a.instance, 0)
	if hwnd == 0 {
		return apiErr("打开画历窗口", e)
	}
	a.hwnd = hwnd
	if err := a.createControls(); err != nil {
		return err
	}
	a.size(windowDPI(hwnd), true)
	if err := a.syncPage(today()); err != nil {
		return err
	}
	a.ready = true
	return nil
}
