import AppKit
import CoreGraphics

struct DisplayTarget {
    let key: String
    let name: String
    let width: Int
    let height: Int
    let read: () -> URL?
    let set: (URL) throws -> Void

    @MainActor static func screens() -> [DisplayTarget] {
        NSScreen.screens.map { screen in
            let number = screen.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? NSNumber
            let uuid = number.flatMap { CGDisplayCreateUUIDFromDisplayID($0.uint32Value)?.takeRetainedValue() }
            let id = uuid.map { CFUUIDCreateString(nil, $0) as String } ?? (number?.stringValue ?? screen.localizedName)
            let size = screen.convertRectToBacking(screen.frame).size
            return DisplayTarget(key: id, name: screen.localizedName, width: Int(size.width), height: Int(size.height),
                read: { NSWorkspace.shared.desktopImageURL(for: screen) },
                set: { url in try NSWorkspace.shared.setDesktopImageURL(url, for: screen, options: [:]) })
        }
    }
}

final class Desktop {
    let book: Almanac
    let press: Press
    let folder: URL
    private let fm = FileManager.default
    private var index: URL { folder.appendingPathComponent("desktop.json") }

    struct State: Codable {
        var originals: [String: URL] = [:]
        var files: [String] = []
    }

    init(book: Almanac, folder: URL) {
        self.book = book
        press = Press(book)
        self.folder = folder
    }

    private func load() throws -> State {
        if !fm.fileExists(atPath: index.path) { return State() }
        return try JSONDecoder().decode(State.self, from: Data(contentsOf: index))
    }
    private func save(_ state: State) throws {
        try JSONEncoder().encode(state).write(to: index, options: .atomic)
    }

    private func own(_ url: URL) -> Bool {
        url.deletingLastPathComponent().standardizedFileURL.path == folder.standardizedFileURL.path
    }

    var canRestore: Bool { (try? load().originals.isEmpty) == false }

    func export(_ date: Date, width: Int, height: Int, to url: URL) throws {
        try Press.save(press.render(book.page(date), width: width, height: height), to: url)
    }

    // The OS caches a file by URL. A later successful download must
    // therefore switch from the offline URL to a different, final URL.
    private func imageKey(_ page: Leaf) -> String {
        let state = book.gallery.isAvailable(page.artwork) ? "ready" : "offline"
        return "\(book.selection.rawValue)-\(state)-\(page.key)"
    }

    // Reserve a new path each day: macOS caches desktop images by URL.
    @discardableResult
    func apply(_ date: Date, to screens: [DisplayTarget], force: Bool) throws -> Int {
        guard !screens.isEmpty else { throw CalendarFailure.message("暂时读不到显示器，稍后会重试。") }
        try fm.createDirectory(at: folder, withIntermediateDirectories: true)
        var state = try load()
        let page = book.page(date)
        let key = imageKey(page)
        var failures = [String]()
        var rendered = Set<String>()
        for screen in screens {
            do {
                let name = "Leaf-\(key)-\(screen.width)x\(screen.height).jpg"
                let url = folder.appendingPathComponent(name)
                let previous = screen.read()
                if !force, previous?.standardizedFileURL == url.standardizedFileURL, fm.fileExists(atPath: url.path) { continue }
                if !rendered.contains(name) {
                    try export(date, width: screen.width, height: screen.height, to: url)
                    rendered.insert(name)
                    state.files.removeAll { $0 == name }
                    state.files.append(name)
                }
                if let src = previous, !own(src), src.isFileURL, fm.isReadableFile(atPath: src.path) {
                    state.originals[screen.key] = src
                }
                try save(state)
                try screen.set(url)
            } catch {
                failures.append("\(screen.name) · \(error.localizedDescription)")
            }
        }
        guard failures.isEmpty else { throw CalendarFailure.message(failures.joined(separator: "\n")) }
        // Only retire our own ledgered exports. Preserve every current display size.
        let limit = max(8, screens.count * 3)
        if state.files.count > limit {
            let inUse = Set(screens.compactMap { $0.read()?.lastPathComponent })
            for name in Array(state.files.dropLast(limit)) where !inUse.contains(name) {
                guard name.range(of: #"^Leaf-(?:(?:mao|jay)-)?(?:(?:ready|offline)-)?[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]+x[0-9]+\.jpg$"#, options: .regularExpression) != nil else { continue }
                let old = folder.appendingPathComponent(name)
                if fm.fileExists(atPath: old.path) { try fm.removeItem(at: old) }
                state.files.removeAll { $0 == name }
            }
            try save(state)
        }
        return screens.count
    }

    func confirmed(_ date: Date, on screens: [DisplayTarget]) -> Bool {
        let key = imageKey(book.page(date))
        return !screens.isEmpty && screens.allSatisfy { screen in
            let expected = folder.appendingPathComponent("Leaf-\(key)-\(screen.width)x\(screen.height).jpg")
            return screen.read()?.standardizedFileURL == expected.standardizedFileURL && fm.isReadableFile(atPath: expected.path)
        }
    }

    func restore(on screens: [DisplayTarget]) throws {
        var state = try load()
        var count = 0
        for screen in screens {
            guard let original = state.originals[screen.key],
                  original.isFileURL, fm.isReadableFile(atPath: original.path),
                  let current = screen.read(), own(current) else { continue }
            try screen.set(original)
            count += 1
            if screen.read()?.standardizedFileURL == original.standardizedFileURL {
                state.originals.removeValue(forKey: screen.key)
            }
        }
        guard count > 0 else { throw CalendarFailure.message("没有可还原的原图，请前往系统设置选取墙纸。") }
        try save(state)
        if screens.contains(where: { $0.read().map(own) == true }) {
            throw CalendarFailure.message("部分显示器尚未确认还原，请检查系统设置中的墙纸。")
        }
    }
}
