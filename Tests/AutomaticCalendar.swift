import AppKit
import CryptoKit

// Real calendar, notification handling, renderer and desktop writer. The clock,
// display and all three data directories are private to this test.
@main @MainActor enum AutomaticCalendar {
    final class Clock {
        var now: Date
        init(_ date: Date) { now = date }
    }
    static func main() throws {
        let fm = FileManager.default
        let root = fm.temporaryDirectory.appendingPathComponent("LeafClock-" + UUID().uuidString)
        try fm.createDirectory(at: root, withIntermediateDirectories: true)
        defer { try? fm.removeItem(at: root) }
        let source = URL(fileURLWithPath: "Resources")
        for name in ["quotes.json", "songs.json"] {
            try fm.copyItem(at: source.appendingPathComponent(name), to: root.appendingPathComponent(name))
        }
        let calendar = Leaf.calendar()
        func day(_ y: Int, _ m: Int, _ d: Int, _ h: Int = 12) -> Date {
            calendar.date(from: DateComponents(year: y, month: m, day: d, hour: h))!
        }
        // A usable catalogue without either packaged or cached illustrations.
        let manifest = root.appendingPathComponent("gallery.json")
        try fm.copyItem(at: source.appendingPathComponent("gallery.json"), to: manifest)
        let empty = try ArtStore(root: root, cacheDirectory: root.appendingPathComponent("no-cache"))
        func digest(_ img: CGImage) -> SHA256.Digest {
            SHA256.hash(data: img.dataProvider!.data! as Data)
        }
        for theme in CalendarTheme.allCases {
            let book = try Almanac(root: root, selection: theme, gallery: empty)
            let press = Press(book)
            var tones = Set<String>()
            for n in 0..<book.entries.count {
                let leaf = book.page(calendar.date(byAdding: .day, value: n, to: day(2026,12,31))!)
                guard tones.insert(leaf.entry.tone ?? "normal").inserted else { continue }
                precondition(empty.contains(leaf.artwork) && !empty.isAvailable(leaf.artwork))
                let bg = try press.render(leaf, width: 960, height: 540, layer: .landscape)
                let page = try press.render(leaf, width: 960, height: 540)
                let saver = try press.render(leaf, width: 960, height: 540, saverStep: 0)
                precondition(digest(bg) != digest(page) && digest(saver) != digest(page))
            }
            precondition(!tones.isEmpty)
        }
        try Data("{".utf8).write(to: manifest)
        precondition((try? ArtStore(root: root)) == nil)
        let clock = Clock(day(2026,12,31,23))
        var current: URL?
        var writes = 0
        let fake = DisplayTarget(key: "fake", name: "test", width: 960, height: 540,
                                 read: { current }, set: { current = $0; writes += 1 })
        let model = CalendarModel(resourceRoot: root, clock: { clock.now }, displays: { [fake] },
                                  desktopFolder: root.appendingPathComponent("wall"))
        precondition(model.isToday && model.leaf.key == "2026-12-31" && model.picture != nil)
        precondition(!model.book.gallery.contains(model.leaf.artwork) && !model.artNote.isEmpty)
        model.daily = true
        model.start()
        func check(_ key: String, _ count: Int) {
            precondition(model.leaf.key == key && model.isToday && model.picture != nil, key)
            precondition(writes == count && current?.lastPathComponent.contains(key) == true, key)
            precondition(model.desktop.confirmed(clock.now, on: [fake]))
        }
        check("2026-12-31", 1)
        model.move(-2)
        model.checkDay()
        precondition(!model.isToday && model.leaf.key == "2026-12-29" && writes == 1)
        clock.now = day(2027,1,1,0)
        model.checkDay()
        model.checkDay()
        check("2027-01-01", 2)
        model.move(1)
        NSWorkspace.shared.notificationCenter.post(name: NSWorkspace.didWakeNotification, object: nil)
        NotificationCenter.default.post(name: NSApplication.didChangeScreenParametersNotification, object: nil)
        RunLoop.main.run(until: Date().addingTimeInterval(2.25))
        check("2027-01-01", 2)
        model.move(-1)
        clock.now = day(2027,2,1)
        model.synchronizeDate(returnToToday: true)
        check("2027-02-01", 3)
        model.move(-3)
        clock.now = day(2028,2,29)
        model.select(model.selection == .mao ? .jay : .mao, checking: true)
        precondition(model.leaf.key == "2028-02-29" && model.isToday)
        model.checkDay()
        check("2028-02-29", 4)
        clock.now = day(2027,12,31)
        model.checkDay()
        check("2027-12-31", 5)
        model.daily = false
        clock.now = day(2028,1,1)
        model.checkDay()
        precondition(model.leaf.key == "2028-01-01" && model.isToday && writes == 5)
        print("PASS startup, preview, midnight, wake, missed notifications, theme change, leap day, clock rollback, disabled desktop, missing artwork and corrupt catalogue")
    }
}
