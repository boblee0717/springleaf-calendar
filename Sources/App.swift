import AppKit
import SwiftUI
import ServiceManagement
import UniformTypeIdentifiers

private let saverName = "朝夕画历.saver"
private let saverBundle = Bundle.main.resourceURL!.appendingPathComponent(saverName, isDirectory: true)
private let localLibrary = FileManager.default.urls(for: .libraryDirectory, in: .userDomainMask)[0]
private let installedSaver = localLibrary.appendingPathComponent("Screen Savers").appendingPathComponent(saverName, isDirectory: true)
private let defaultsKey = "useDailyDesktop"

@MainActor final class CalendarModel: NSObject, ObservableObject {
    let updater = UpdateController()
    private(set) var book: Almanac
    let press: Press
    private(set) var desktop: Desktop
    @Published var selection = ThemeStore.read()
    @Published var leaf: Leaf
    @Published var picture: CGImage?
    @Published var daily = UserDefaults.standard.bool(forKey: defaultsKey)
    @Published var login = SMAppService.mainApp.status == .enabled
    @Published var installed = false
    @Published var olderSaver = false
    @Published var note = ""
    @Published var artNote = ""
    private var waitingForArt = Set<String>()
    private var previewRequest: DispatchWorkItem?
    private var retryArtwork: Timer?
    private var waitingDesktop: String?

    @Published var warning = false
    @Published var isToday = true
    @Published var showingAccount = false
    private(set) var previewDate: Date
    private let clock: () -> Date
    private let displays: @MainActor () -> [DisplayTarget]
    private var lastDate: String
    private var wantsToday = false
    private var dayCheck: Timer?
    private var midnight: Timer?
    private var retry: Timer?
    private var pending: DispatchWorkItem?
    private var attempt = 0
    private var lastScreens = ""

    init(resourceRoot: URL = saverBundle.appendingPathComponent("Contents/Resources"), artwork: ArtStore? = nil,
         clock: @escaping () -> Date = Date.init, displays: (@MainActor () -> [DisplayTarget])? = nil,
         desktopFolder: URL? = nil) {
        self.clock = clock
        self.displays = displays ?? { DisplayTarget.screens() }
        let now = clock()
        previewDate = now
        do {
            book = try Almanac(root: resourceRoot, selection: ThemeStore.read(), gallery: artwork)
            press = Press(book)
            let first = book.page(now)
            leaf = first
            lastDate = first.key
            let path = desktopFolder ?? localLibrary.appendingPathComponent("Application Support/朝夕画历", isDirectory: true)
            desktop = Desktop(book: book, folder: path)
        } catch {
            NSAlert(error: error).runModal()
            exit(1)
        }
        super.init()
        refreshSettings()
        show(clock())
    }

    func refreshSettings() {
        let info = installedSaver.appendingPathComponent("Contents/Info.plist")
        let installedInfo = (try? Data(contentsOf: info)).flatMap { try? PropertyListSerialization.propertyList(from: $0, format: nil) as? [String:Any] }
        installed = installedInfo?["CFBundleIdentifier"] as? String == "local.springleaf.calendar.saver"
        let current = Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String
        olderSaver = installed && (installedInfo?["CFBundleVersion"] as? String) != current
        login = SMAppService.mainApp.status == .enabled
    }

    func start() {
        let system = NotificationCenter.default
        for event in [Notification.Name.NSCalendarDayChanged, .NSSystemTimeZoneDidChange,
                      .NSSystemClockDidChange, NSApplication.didChangeScreenParametersNotification] {
            system.addObserver(self, selector: #selector(resume), name: event, object: nil)
        }
        let space = NSWorkspace.shared.notificationCenter
        for event in [NSWorkspace.didWakeNotification, NSWorkspace.screensDidWakeNotification,
                      NSWorkspace.sessionDidBecomeActiveNotification, NSWorkspace.activeSpaceDidChangeNotification] {
            space.addObserver(self, selector: #selector(resume), name: event, object: nil)
        }
        // A sleep or clock adjustment can skip the midnight timer and its notifications.
        dayCheck?.invalidate()
        let timer = Timer(timeInterval: 30, target: self, selector: #selector(checkDay), userInfo: nil, repeats: true)
        timer.tolerance = 3
        dayCheck = timer
        RunLoop.main.add(timer, forMode: .common)
        synchronizeDate(returnToToday: true)
    }

    @objc private func resume(_ notification: Notification) {
        // A display/Space change often follows a wake. Coalescing the two
        // must not discard the wake, or cancel a deliberate preview on its own.
        if notification.name != NSApplication.didChangeScreenParametersNotification &&
           notification.name != NSWorkspace.activeSpaceDidChangeNotification {
            wantsToday = true
        }
        pending?.cancel()
        let item = DispatchWorkItem { [weak self] in
            guard let self else { return }
            self.synchronizeDate(returnToToday: self.wantsToday)
            self.wantsToday = false
        }
        pending = item
        DispatchQueue.main.asyncAfter(deadline: .now() + 2, execute: item)
    }

    @objc func checkDay() {
        guard book.page(clock()).key != lastDate else { return }
        synchronizeDate()
    }

    private func schedule(_ now: Date) {
        midnight?.invalidate()
        guard let next = Leaf.calendar().dateInterval(of: .day, for: now)?.end else { return }
        let timer = Timer(fire: next.addingTimeInterval(0.5), interval: 0, repeats: false) { [weak self] _ in
            Task { @MainActor in self?.synchronizeDate() }
        }
        midnight = timer
        RunLoop.main.add(timer, forMode: .common)
    }

    func synchronizeDate(returnToToday: Bool = false) {
        let now = clock()
        let key = book.page(now).key
        let screens = displays()
        let layout = screens.map { "\($0.key)-\($0.width)x\($0.height)" }.joined()
        schedule(now)
        if key != lastDate || (returnToToday && (!isToday || leaf.key != key)) {
            show(now)
        } else {
            // When changing zones the civil day can stay the same even
            // though the previous preview instant now falls on another day.
            if returnToToday { previewDate = now }
            if !artNote.isEmpty { loadPreviewIfNeeded() }
        }
        let changed = lastDate != key || lastScreens != layout
        lastDate = key
        lastScreens = layout
        if daily && (changed || !desktop.confirmed(now, on: screens)) { apply(force: false) }
    }

    // On fast date changes skip intermediate pages. Completion never uses
    // the preview date as the desktop date, and never restores a stale theme.
    private func loadPreviewIfNeeded() {
        previewRequest?.cancel()
        artNote = ""
        let name = leaf.artwork
        guard book.gallery.contains(name) else {
            artNote = "插画清单不完整，已保留日期和文字。请重新安装以恢复插画。"
            return
        }
        guard !book.gallery.isAvailable(name) else { return }
        artNote = "正在从 GitHub 载入插画，暂用本地底图…"
        let request = DispatchWorkItem { [weak self] in
            guard let self, self.leaf.artwork == name else { return }
            self.fetch(name)
        }
        previewRequest = request
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.22, execute: request)
    }

    private func fetch(_ name: String) {
        guard book.gallery.contains(name), waitingForArt.insert(name).inserted else { return }
        book.gallery.request(name) { [weak self] ok in
            guard let self else { return }
            self.waitingForArt.remove(name)
            let current = self.leaf.artwork == name
            let desktopNeedsIt = self.daily && self.waitingDesktop == name &&
                                  self.book.page(self.clock()).artwork == name
            guard current || desktopNeedsIt else { return }
            if ok {
                if current { self.show(self.previewDate) }
                if desktopNeedsIt { self.apply(force: false) }
            } else {
                if current { self.artNote = "插画暂不可用，已保留当天文字，稍后自动重试。" }
                self.scheduleArtworkRetry()
            }
        }
    }

    private func scheduleArtworkRetry() {
        guard retryArtwork == nil else { return }
        retryArtwork = Timer.scheduledTimer(withTimeInterval: 60, repeats: false) { [weak self] _ in
            Task { @MainActor in
                guard let self else { return }
                self.retryArtwork = nil
                if !self.artNote.isEmpty { self.fetch(self.leaf.artwork) }
                if self.daily, let name = self.waitingDesktop, name == self.book.page(self.clock()).artwork {
                    self.fetch(name)
                }
            }
        }
    }

    func show(_ date: Date) {
        do {
            let candidate = book.page(date)
            let image = try press.render(candidate, width: 1600, height: 900)
            picture = image
            leaf = candidate
            previewDate = date
            isToday = candidate.key == book.page(clock()).key
            loadPreviewIfNeeded()
        } catch { report(error.localizedDescription, error: true) }
    }

    func select(_ new: CalendarTheme, checking: Bool = false) {
        guard new != selection else { return }
        do {
            let next = try Almanac(root: book.root, selection: new, gallery: book.gallery)
            let now = clock()
            let today = next.page(now)
            let date = lastDate == today.key ? previewDate : now
            let page = next.page(date)
            let image = try press.render(page, width: 1600, height: 900)
            if !checking { try ThemeStore.save(new) }
            book = next
            desktop = Desktop(book: next, folder: desktop.folder)
            selection = new
            previewDate = date
            isToday = page.key == today.key
            leaf = page
            picture = image
            report("")
            waitingDesktop = nil
            loadPreviewIfNeeded()
            if daily && !checking { apply(force: true) }
        } catch { report(error.localizedDescription, error: true) }
    }

    func move(_ n: Int) {
        if let date = Leaf.calendar().date(byAdding: .day, value: n, to: previewDate) { show(date) }
    }

    func report(_ message: String, error: Bool = false) {
        warning = error
        note = message
    }

    func toggleDaily(_ enabled: Bool) {
        daily = enabled
        waitingDesktop = nil
        UserDefaults.standard.set(enabled, forKey: defaultsKey)
        attempt += 1
        retry?.invalidate()
        if enabled {
            show(clock())
            apply(force: true)
        } else {
            report("已暂停换页，当前墙纸保持不变。")
        }
    }

    func apply(force: Bool) {
        guard daily else { return }
        attempt += 1
        let token = attempt
        retry?.invalidate()
        let now = clock()
        let screens = displays()
        let today = book.page(now)
        waitingDesktop = book.gallery.isAvailable(today.artwork) ? nil : today.artwork
        if let requested = waitingDesktop { fetch(requested) }
        do {
            try desktop.apply(now, to: screens, force: force)
            report("正在确认今天的桌面…")
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
                guard let self, self.daily, self.attempt == token else { return }
                if self.desktop.confirmed(now, on: self.displays()) {
                    if self.waitingDesktop != nil { self.report("今日先用本地底图，联网后自动补图。"); return }
                    self.report("已更新到 \(self.book.page(now).key)，下次在午夜换页。")
                } else {
                    self.report("墙纸已提交，系统尚未确认。请检查当前桌面。", error: true)
                }
            }
        } catch {
            report(error.localizedDescription, error: true)
            retry = Timer.scheduledTimer(withTimeInterval: 90, repeats: false) { [weak self] _ in
                Task { @MainActor in self?.apply(force: false) }
            }
        }
    }

    func restore() {
        toggleDaily(false)
        do {
            try desktop.restore(on: displays())
            report("已暂停换页并还原原图。")
        } catch { report(error.localizedDescription, error: true) }
    }

    func setLogin(_ on: Bool) {
        do {
            let service = SMAppService.mainApp
            if on {
                if service.status != .requiresApproval { try service.register() }
            } else { try service.unregister() }
            refreshSettings()
            if service.status == .requiresApproval {
                report("请在系统设置中允许「朝夕画历」登录时启动。", error: true)
                SMAppService.openSystemSettingsLoginItems()
            } else if login != on {
                report("系统尚未确认登录项，请查看「登录项与扩展」。", error: true)
            } else { report(on ? "登录后会在菜单栏运行。" : "已关闭登录时启动。") }
        } catch {
            refreshSettings()
            report(error.localizedDescription, error: true)
        }
    }

    func openSaver() {
        refreshSettings()
        if olderSaver {
            if !NSWorkspace.shared.open(saverBundle) {
                report("请在系统设置中更新同名屏保。", error: true)
            }
            return
        }
        if !installed {
            do {
                let fm = FileManager.default
                try fm.createDirectory(at: installedSaver.deletingLastPathComponent(), withIntermediateDirectories: true)
                try fm.copyItem(at: saverBundle, to: installedSaver)
                refreshSettings()
                guard installed else { throw CalendarFailure.message("系统未识别屏保包。") }
            } catch {
                report(error.localizedDescription, error: true)
                return
            }
        }
        let url = URL(string: "x-apple.systempreferences:com.apple.Wallpaper-Settings.extension")!
        if !NSWorkspace.shared.open(url) { report("请打开「系统设置 → 墙纸 → 屏幕保护程序」。", error: true) }
    }

    func export() {
        guard book.gallery.contains(leaf.artwork) else {
            loadPreviewIfNeeded()
            return
        }
        guard book.gallery.isAvailable(leaf.artwork) else {
            artNote = "请等原图载入后再导出。"
            fetch(leaf.artwork)
            return
        }
        let requested = previewDate
        let exporter = desktop
        let panel = NSSavePanel()
        panel.allowedContentTypes = [.jpeg]
        panel.nameFieldStringValue = "朝夕画历-\(selection.title)-\(leaf.key).jpg"
        panel.prompt = "导出"
        let screen = DisplayTarget.screens().first
        if panel.runModal() == .OK, let url = panel.url {
            do {
                try exporter.export(requested, width: screen?.width ?? 3840, height: screen?.height ?? 2160, to: url)
                report("已导出 \(url.lastPathComponent)")
            } catch { report(error.localizedDescription, error: true) }
        }
    }
}

private struct AccountCard: View {
    @ObservedObject var model: CalendarModel
    var body: some View {
        VStack(spacing: 8) {
            Text("BobLee 的流水账").font(.system(size: 21,weight:.semibold))
            Text("微信扫一扫，关注公众号").font(.callout).foregroundStyle(.secondary)
            if let url = Bundle.main.url(forResource:"OfficialAccount",withExtension:"png"),
               let symbol = NSImage(contentsOf:url) {
                Image(nsImage:symbol).interpolation(.none).resizable().frame(width:255,height:255)
                    .background(Color.white).clipShape(RoundedRectangle(cornerRadius:12))
                    .accessibilityLabel("BobLee 的流水账，微信公众号二维码")
                    .padding(.vertical,8)
            }
            Button("关闭") { model.showingAccount = false }
                .keyboardShortcut(.cancelAction).controlSize(.large)
        }
        .padding(.vertical,24).padding(.horizontal,32)
        .background(Color(nsColor:.windowBackgroundColor))
    }
}

private struct CalendarWindow: View {
    @ObservedObject var model: CalendarModel
    private let cinnabar = Color(red: 0.69, green: 0.20, blue: 0.13)

    var body: some View {
        VStack(spacing: 0) {
            if let image = model.picture {
                Image(decorative: image, scale: 1).resizable().frame(width: 768, height: 432)
                    .accessibilityLabel(model.leaf.title + "，" + model.leaf.entry.text)
            }
            HStack(spacing: 9) {
                Button { model.move(-1) } label: { Image(systemName: "chevron.left").frame(width: 17,height: 20) }
                    .keyboardShortcut(.leftArrow, modifiers: []).help("上一天")
                Label(model.leaf.title, systemImage: "calendar")
                    .font(.system(size: 14, weight: .medium)).monospacedDigit()
                    .help(model.isToday ? "自动跟随电脑的本地日期" : "正在预览，点击「今天」返回")
                Button { model.move(1) } label: { Image(systemName: "chevron.right").frame(width: 17,height: 20) }
                    .keyboardShortcut(.rightArrow, modifiers: []).help("下一天")
                Button("今天") { model.synchronizeDate(returnToToday: true) }.disabled(model.isToday)
                Spacer(minLength: 6)
                Picker("主题", selection: Binding(get: { model.selection }, set: { model.select($0) })) {
                    ForEach(CalendarTheme.allCases, id: \.self) { item in Text(item.title).tag(item) }
                }.labelsHidden().pickerStyle(.segmented).frame(width: 196)
                Spacer(minLength: 6)
                Link(destination: model.leaf.entry.url) { Label(model.selection == .mao ? "语录出处" : "歌曲信息", systemImage: "arrow.up.right.square") }
                Divider().frame(height: 14)
                Button(action: model.export) { Label("导出墙纸", systemImage: "square.and.arrow.up") }
                    .keyboardShortcut("s", modifiers: [.command])
            }
            .buttonStyle(.plain).foregroundStyle(Color.primary.opacity(0.85))
            .padding(.horizontal, 22).frame(height: 49)
            Divider()
            VStack(spacing: 16) {
                HStack(spacing: 14) {
                    Image(systemName: "desktopcomputer").font(.system(size: 21)).foregroundColor(cinnabar).frame(width: 27)
                    VStack(alignment: .leading, spacing: 4) {
                        Text("每日桌面").font(.headline)
                        Text("开启即应用今天的画历，午夜换页，睡眠后唤醒时补换。")
                            .font(.callout).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Toggle("登录时启动", isOn: Binding(get: { model.login }, set: model.setLogin))
                        .toggleStyle(.checkbox).font(.callout)
                    Toggle("每日桌面", isOn: Binding(get: { model.daily }, set: model.toggleDaily))
                        .labelsHidden().toggleStyle(.switch)
                }
                Divider()
                HStack(spacing: 14) {
                    Image(systemName: "moon.stars").font(.system(size: 21)).foregroundColor(cinnabar).frame(width: 27)
                    VStack(alignment: .leading, spacing: 4) {
                        Text("屏幕保护程序").font(.headline)
                        Text("在墙纸设置中选择「屏幕保护程序 → 自定义 → 其他 → 朝夕画历」。")
                            .font(.callout).foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button(model.olderSaver ? "更新屏保…" : model.installed ? "打开墙纸设置…" : "安装并打开设置…", action: model.openSaver)
                        .controlSize(.large)
                }
            }.padding(.horizontal, 26).padding(.vertical, 18)
            Divider()
            HStack {
                Text(!model.artNote.isEmpty ? model.artNote : model.note.isEmpty ? "朝夕画历 2027   ·   \(model.leaf.entry.theme)   /   \(model.leaf.entry.style)   ·   关闭窗口后可从菜单栏打开" : model.note)
                    .lineLimit(2).font(.caption).foregroundStyle(model.warning ? Color.red : Color.secondary)
                Spacer()
                if !model.artNote.isEmpty && model.book.gallery.contains(model.leaf.artwork) { Button("重试") { model.show(model.previewDate) }.buttonStyle(.link).font(.caption) }
                if model.desktop.canRestore { Button("还原原图", action: model.restore).buttonStyle(.link).font(.caption) }
                if model.daily { Button("立即刷新") { model.apply(force: true) }.buttonStyle(.link).font(.caption) }
                Button { model.showingAccount = true } label: {
                    Label("关注公众号",systemImage:"qrcode")
                }.buttonStyle(.plain).font(.caption).foregroundStyle(.green).fixedSize()
                    .help("微信扫码关注 BobLee 的流水账")
                Divider().frame(height:12).padding(.horizontal,3)
                UpdateButton(controller:model.updater)
            }.padding(.horizontal, 24).frame(height: 39)
        }
        .frame(width: 768)
        .background(Color(nsColor: .windowBackgroundColor))
        .sheet(isPresented:$model.showingAccount) { AccountCard(model:model) }
        .tint(cinnabar)
        .ignoresSafeArea()
    }
}

#if !INTEGRATION_TEST
@main
#endif
@MainActor final class AppDelegate: NSObject, NSApplicationDelegate, NSWindowDelegate {
    private var status: NSStatusItem!
    private var window: NSWindow?
    private var model: CalendarModel!
    private var alwaysShow = false

    static func main() {
        if CommandLine.arguments.dropFirst().first == UpdateInstaller.argument {
            UpdateInstaller.receive()
            return
        }
        let application = NSApplication.shared
        let delegate = AppDelegate()
        application.delegate = delegate
        withExtendedLifetime(delegate) { application.run() }
    }

    func applicationDidFinishLaunching(_ notification: Notification) {
        model = CalendarModel()
        if CommandLine.arguments.contains("--check-window") {
            model.daily = false
            openWindow()
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.7) { [self] in
                guard let view = window?.contentView, view.bounds.height > 600,
                      let buffer = view.bitmapImageRepForCachingDisplay(in: view.bounds) else { exit(2) }
                view.cacheDisplay(in: view.bounds, to: buffer)
                guard let image = buffer.cgImage else { exit(3) }
                do {
                    try Press.save(image, to: URL(fileURLWithPath: "build/window.png"))
                    let first = model.leaf
                    model.move(1)
                    guard model.leaf.key != first.key, model.leaf.entry != first.entry, !model.isToday else { exit(4) }
                    model.move(-1)
                    guard model.leaf.key == first.key, model.isToday else { exit(5) }
                    let previous = model.selection
                    model.select(previous == .mao ? .jay : .mao, checking:true)
                    guard model.selection != previous, model.leaf.key == first.key, model.leaf.entry != first.entry,
                          model.leaf.entry.url != first.entry.url else { exit(7) }
                    DispatchQueue.main.asyncAfter(deadline:.now()+0.45) { [self] in
                        view.cacheDisplay(in:view.bounds,to:buffer)
                        guard let other = buffer.cgImage else { exit(8) }
                        do { try Press.save(other,to:URL(fileURLWithPath:"build/alternate.png")) }
                        catch { print(error); exit(9) }
                        model.select(previous,checking:true)
                        guard model.leaf.entry == first.entry, ThemeStore.read() == previous else { exit(10) }
                        print("PASS two themes, original restored",previous.title)
                        if CommandLine.arguments.contains("--check-account") {
                            model.showingAccount = true
                            DispatchQueue.main.asyncAfter(deadline:.now()+0.80) { [self] in
                                guard let sheet=window?.attachedSheet?.contentView,
                                      let snap=sheet.bitmapImageRepForCachingDisplay(in:sheet.bounds)
                                else {exit(11)}
                                sheet.cacheDisplay(in:sheet.bounds,to:snap)
                                guard let qr=snap.cgImage else {exit(12)}
                                do {try Press.save(qr,to:URL(fileURLWithPath:"build/account.png"))} catch {print(error);exit(13)}
                                model.showingAccount = false
                                print("PASS account sheet",sheet.bounds)
                                exit(0)
                            }
                        } else {exit(0)}
                    }
                    print("PASS view", view.bounds, "preview", first.key, "next/back", "daily", model.daily, "login", model.login, "installed", model.installed)
                } catch { print(error); exit(6) }
            }
            return
        }
        status = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
        status.button?.image = NSImage(systemSymbolName: "calendar", accessibilityDescription: "朝夕画历")
        status.button?.toolTip = "朝夕画历"
        makeMenu()
        model.start()
        model.updater.start()
        if CommandLine.arguments.contains("--update-restored") {
            model.report("新版本未能启动，已恢复原版本。", error: true)
        }
        let event = NSAppleEventManager.shared().currentAppleEvent
        let atLogin = event?.paramDescriptor(forKeyword: AEKeyword(keyAEPropData))?.enumCodeValue == UInt32(keyAELaunchedAsLogInItem)
        if !atLogin || CommandLine.arguments.contains("--preview") || alwaysShow { openWindow() }
    }

    private func makeMenu() {
        let menu = NSMenu()
        menu.addItem(withTitle: "打开朝夕画历", action: #selector(openWindow), keyEquivalent: "o").target = self
        menu.addItem(withTitle: "屏保设置…", action: #selector(saver), keyEquivalent: "").target = self
        let update = menu.addItem(withTitle:model.updater.title, action:#selector(checkUpdates), keyEquivalent:"")
        update.target = self
        model.updater.menuItem = update
        menu.addItem(.separator())
        menu.addItem(withTitle: "退出朝夕画历", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        status.menu = menu
        let mainMenu = NSMenu()
        let appItem = mainMenu.addItem(withTitle: "朝夕画历", action: nil, keyEquivalent: "")
        let appMenu = NSMenu()
        appMenu.addItem(withTitle: "关闭窗口", action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w")
        appMenu.addItem(withTitle: "退出朝夕画历", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        appItem.submenu = appMenu
        NSApp.mainMenu = mainMenu
    }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        model?.updater.installing == true ? .terminateCancel : .terminateNow
    }

    @objc private func checkUpdates() {
        if window?.isVisible != true { openWindow() }
        model.updater.action()
    }

    @objc private func saver() { model.openSaver() }

    @objc private func openWindow() {
        guard let model else { alwaysShow = true; return }
        if window == nil {
            let host = NSHostingView(rootView: CalendarWindow(model: model))
            host.safeAreaRegions = []
            let frame = NSRect(origin: .zero, size: host.fittingSize)
            let win = NSWindow(contentRect: frame, styleMask: [.titled, .closable, .miniaturizable, .fullSizeContentView],
                               backing: .buffered, defer: false)
            win.title = "朝夕画历"
            win.titleVisibility = .hidden
            win.titlebarAppearsTransparent = true
            win.isMovableByWindowBackground = true
            win.delegate = self
            win.isReleasedWhenClosed = false
            win.contentView = host
            win.center()
            window = win
        }
        model.refreshSettings()
        model.synchronizeDate(returnToToday: true)
        window?.makeKeyAndOrderFront(nil)
        NSApp.activate()
    }
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows: Bool) -> Bool {
        openWindow()
        return true
    }
    func windowDidDeminiaturize(_ notification: Notification) {
        model?.synchronizeDate(returnToToday: true)
    }
    func applicationDidBecomeActive(_ notification: Notification) {
        model?.refreshSettings()
        model?.checkDay()
    }
}
