import Foundation
import ImageIO
import CoreGraphics

private final class SimulatedDisplay {
    var current: URL
    var calls = 0
    var writesAllowed = true
    let id: String
    let w: Int, h: Int
    init(_ id: String, _ w: Int, _ h: Int, _ current: URL) {
        self.current = current
        self.id = id
        self.w = w
        self.h = h
    }
    var target: DisplayTarget {
        DisplayTarget(key: id, name: id, width: w, height: h,
            read: { self.current }, set: { url in
                if !self.writesAllowed { throw CalendarFailure.message("unavailable") }
                self.calls += 1
                self.current = url
            })
    }
}

@main struct Checks {
    static func main() throws {
        let book = try Almanac(root: URL(fileURLWithPath: "Resources"))
        let press = Press(book)
        let entries = book.entries
        precondition(entries.count == 366)
        precondition(Set(entries.map(\.text)).count == entries.count && Set(entries.map(\.url)).count == entries.count)
        for (i, entry) in entries.enumerated() {
            precondition(entry.lines.joined() == entry.text, "broken text \(i)")
            precondition(entry.lines.count <= 3 && entry.lines.count >= 1 && entry.lines.allSatisfy { !$0.isEmpty && $0.count <= 14 }, "lines \(i): \(entry.lines)")
            precondition(entry.url.scheme == "https" && entry.url.host != nil)
        }
        precondition(Set(entries.dropFirst().map(\.artwork)).count == 29)
        for n in 1...365 {
            let row = entries[n]
            if n > 1 { precondition(row.style != entries[n-1].style) }
            precondition(!entries[max(0,n-6)..<n].contains { $0.artwork == row.artwork })
            precondition(row.date?.hasPrefix("2027-") == true)
            precondition(row.lines.allSatisfy { !"。！；，、？”.：".contains($0.first!) })
        }
        let cal = Leaf.calendar()
        func date(_ y: Int, _ m: Int, _ d: Int, _ hour: Int = 12) -> Date {
            cal.date(from: DateComponents(year: y, month: m, day: d, hour: hour))!
        }
        let day = date(2026,12,31)
        precondition(book.page(day).key == "2026-12-31" && book.page(day).weekday == "星期四")
        precondition(book.page(day).entry.source == "论十大关系")
        precondition(book.page(date(2027,1,1,0)).entry == entries[1])
        precondition(book.page(date(2027,2,6)).moon == "农历正月初一")
        precondition(book.page(date(2025,7,25)).moon == "农历闰六月初一")
        precondition(book.page(date(2028,2,29)).key == "2028-02-29")
        for id in ["Asia/Shanghai","America/New_York","Europe/Berlin","Pacific/Auckland"] {
            let tz = TimeZone(identifier: id)!
            let c = Leaf.calendar(tz)
            let epoch = c.date(from: DateComponents(year: 2026, month: 12, day: 31))!
            for n in -420...790 {
                let start = c.date(byAdding: .day, value: n, to: epoch)!
                let end = c.dateInterval(of: .day, for: start)!.end
                let a = Leaf(start, entries: entries, zone: tz)
                let b = Leaf(end.addingTimeInterval(-1), entries: entries, zone: tz)
                let next = Leaf(end, entries: entries, zone: tz)
                precondition(a.entry == entries[(n % entries.count + entries.count) % entries.count])
                precondition(a.key == b.key && a.entry == b.entry && b.artwork == a.artwork)
                precondition(next.entry != b.entry && next.artwork != b.artwork && next.key != b.key)
            }
        }
        print("PASS 366 distinct quotes and sources, lunar month, leap day, 4844 local date transitions")
        let jay = try Almanac(root: book.root, selection: .jay)
        let lyrics = jay.entries.dropFirst()
        precondition(lyrics.count == 365 && Set(lyrics.map(\.text)).count == 365)
        precondition(Set(lyrics.map(\.artwork)).count == 365)
        precondition(Set(lyrics.map(\.source)).count == 187)
        var seen = [String: Int]()
        for (n,song) in jay.entries.enumerated() {
            let d = cal.date(byAdding: .day, value:n, to:day)!
            let page = jay.page(d)
            precondition(page.key == song.date && page.entry == song && song.url.scheme == "https")
            precondition(song.credit.contains("《" + song.source + "》") && song.credit.contains("周杰伦"))
            if let last = seen[song.source] { precondition(n - last >= 125) }
            seen[song.source] = n
            try autoreleasepool {
                let frame = try press.render(page, width: 1024, height: 576, saverStep: 7)
                precondition(frame.width == 1024)
            }
        }
        print("PASS 365 unique Jay lyric lines and scenes, credit and date mapping")
        let root = URL(fileURLWithPath: "build/tests-\(UUID().uuidString)",isDirectory:true)
        let folder = root.appendingPathComponent("desktops", isDirectory:true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let original = root.appendingPathComponent("original.jpg")
        let desktop = Desktop(book: book, folder: folder)
        try desktop.export(day, width: 160, height: 90, to: original)
        let originalData = try Data(contentsOf: original)
        let a = SimulatedDisplay("horizontal", 640, 360, original)
        let b = SimulatedDisplay("portrait", 390, 844, original)
        let devices = [a.target,b.target]
        precondition(!desktop.confirmed(day, on: []))
        try desktop.apply(day, to: devices, force: true)
        try desktop.apply(day, to: devices, force: false)
        precondition(a.calls == 1 && b.calls == 1 && desktop.confirmed(day, on: devices))
        for d in [a,b] {
            let data = CGImageSourceCreateWithURL(d.current as CFURL,nil)!
            let image = CGImageSourceCreateImageAtIndex(data,0,nil)!
            precondition(image.width == d.w && image.height == d.h)
        }
        let second = Desktop(book: jay, folder: folder)
        let initial = a.current
        precondition(!second.confirmed(day,on:devices))
        try second.apply(day,to:devices,force:false)
        precondition(a.current != initial && second.confirmed(day,on:devices))
        try desktop.apply(day,to:devices,force:false)
        precondition(a.current == initial && !second.confirmed(day,on:devices))
        b.writesAllowed = false
        do {
            try desktop.apply(date(2027,1,1), to: devices, force: false)
            fatalError("partial failure missed")
        } catch { precondition(!desktop.confirmed(date(2027,1,1), on: devices)) }
        b.writesAllowed = true
        for d in 1...10 { try desktop.apply(date(2027,1,d), to: devices, force: false) }
        let managed = try FileManager.default.contentsOfDirectory(atPath: folder.path).filter { $0.hasSuffix(".jpg") }
        precondition(managed.count == 8 && desktop.confirmed(date(2027,1,10), on: devices))
        let restarted = Desktop(book: book, folder: folder)
        try restarted.restore(on: devices)
        let after = try Data(contentsOf: original)
        precondition(a.current.standardizedFileURL == original.standardizedFileURL && b.current.standardizedFileURL == original.standardizedFileURL && after == originalData && !restarted.canRestore)
        print("PASS simulated dual screens, skipped same-day write, failed screen retry, 8-file limit, restore after restart")
        let layouts = [(1280,720),(1280,832),(390,844),(1080,1920),(2560,1080),(360,232)]
        for (i, _) in entries.enumerated() {
            let d = cal.date(byAdding: .day, value: i, to: day)!
            let page = book.page(d)
            precondition(page.entry.date == page.key)
            for (w,h) in layouts {
                try autoreleasepool {
                    let image = try press.render(page, width: w, height: h)
                    precondition(image.width == w && image.height == h)
                }
            }
        }
        print("PASS 2196 page renders across 6 aspect ratios")
    }
}
