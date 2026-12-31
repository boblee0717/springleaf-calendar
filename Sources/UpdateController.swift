import AppKit
import SwiftUI

@MainActor final class UpdateController: ObservableObject {
    let current = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? ""
    private let preferences = UserDefaults.standard
    private let cacheKey = "SignedReleaseEnvelope"
    private let checkKey = "LastSuccessfulUpdateCheck"
    private var clock: Timer?
    private var showResult = false
    @Published private(set) var available: UpdateRelease? { didSet { refreshMenu() } }
    @Published private(set) var activity = "" { didSet { refreshMenu() } }
    private(set) var installing = false
    weak var menuItem: NSMenuItem?
    var title: String {
        if !activity.isEmpty { return activity }
        if let available { return "更新到 \(available.version)…" }
        return "检查更新…"
    }

    private func refreshMenu() {
        menuItem?.title = title
        menuItem?.isEnabled = activity.isEmpty || activity == "正在检查…"
    }

    func start() {
        if let saved = preferences.data(forKey: cacheKey), let key = try? UpdateNetwork.publicKey(in: .main) {
            available = try? UpdateNetwork.verify(saved, current: current, publicKey: key)
        }
        checkIfDue()
        clock = Timer.scheduledTimer(withTimeInterval: 3600,repeats:true) { [weak self] _ in
            Task { @MainActor in self?.checkIfDue() }
        }
    }

    private func checkIfDue() {
        if let previous = preferences.object(forKey: checkKey) as? Date,
           (0..<86400).contains(Date().timeIntervalSince(previous)) { return }
        guard activity.isEmpty else { return }
        check(manual: false)
    }

    func action() {
        if activity == "正在检查…" { showResult = true; return }
        guard activity.isEmpty else { return }
        if let available { offer(available) }
        else { check(manual:true) }
    }

    private func check(manual: Bool) {
        showResult = manual
        activity = "正在检查…"
        Task {
            do {
                let key = try UpdateNetwork.publicKey(in: .main)
                let result = try await UpdateNetwork.check(current:current,publicKey:key)
                preferences.set(Date(),forKey:checkKey)
                preferences.set(result?.envelope,forKey:cacheKey)
                available = result
                activity = ""
                if showResult {
                    if let result { offer(result) }
                    else { alert("已是最新版本", "当前版本 \(current)") }
                }
            } catch {
                activity = ""
                if showResult { alert("暂时无法检查更新",error.localizedDescription) }
            }
        }
    }

    private func alert(_ title: String, _ detail: String) {
        NSApp.activate()
        let alert = NSAlert()
        alert.messageText = title
        alert.informativeText = detail
        alert.addButton(withTitle:"好")
        alert.runModal()
    }

    private func offer(_ release: UpdateRelease) {
        NSApp.activate()
        let prompt = NSAlert()
        prompt.messageText = "更新朝夕画历到 \(release.version)？"
        let size = ByteCountFormatter.string(fromByteCount:Int64(release.size),countStyle:.file)
        let notes = String(release.notes.prefix(900))
        prompt.informativeText = "当前版本 \(current)   ·   下载大小 \(size)\n\n\(notes)\n\n安装后会重新打开应用，同步更新已安装的屏保，保留你的设置。"
        prompt.addButton(withTitle:"下载并安装")
        prompt.addButton(withTitle:"稍后")
        guard prompt.runModal() == .alertFirstButtonReturn else { return }
        activity = "正在下载更新…"
        Task {
            do {
                let zip = try await UpdateNetwork.download(release)
                activity = "正在安装更新…"
                installing = true
                let result = try await Task.detached(priority:.userInitiated) {
                    try UpdateInstaller.handoff(zip,release:release)
                }.value
                installing = false
                switch result {
                case .installed:
                    NSApp.terminate(nil)
                case .manual(let url):
                    activity = ""
                    NSWorkspace.shared.activateFileViewerSelecting([url])
                    alert("已保存校验通过的安装包","无法直接更新当前位置。请退出画历，解压并用新版替换原应用，然后在设置中更新屏保。")
                }
            } catch {
                activity = ""
                installing = false
                alert("未能完成更新",error.localizedDescription)
            }
        }
    }
}

struct UpdateButton: View {
    @ObservedObject var controller: UpdateController
    var body: some View {
        Button(action: controller.action) {
            HStack(spacing:4) {
                if controller.available != nil {
                    Image(systemName:"arrow.down.circle.fill")
                }
                Text(controller.title)
            }
        }
        .font(.caption)
        .buttonStyle(.link)
        .fixedSize()
        .disabled(!controller.activity.isEmpty && controller.activity != "正在检查…")
        .help("当前版本 " + controller.current)
    }
}
