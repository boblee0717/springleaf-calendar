import Foundation

struct Entry: Decodable, Equatable {
    let text: String
    let source: String
    let url: URL

    let artwork: String
    let theme: String
    let style: String
    let lines: [String]
    let credit: String
    let date: String?
    let tone: String?
}

struct Leaf {
    let year, month, day: Int
    let weekday, moon, key, artwork: String
    let entry: Entry
    var monthLabel: String { Self.numbers[month] + "月" }
    var title: String { "\(year) 年 \(month) 月 \(day) 日  ·  \(weekday)" }
    static let numbers = ["","一","二","三","四","五","六","七","八","九","十","十一","十二"]
    static func calendar(_ zone: TimeZone = .autoupdatingCurrent) -> Calendar {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = zone
        return calendar
    }

    init(_ date: Date, entries: [Entry], zone: TimeZone = .autoupdatingCurrent) {
        let cal = Self.calendar(zone)
        let parts = cal.dateComponents([.year,.month,.day,.weekday], from: date)
        year = parts.year!
        month = parts.month!
        day = parts.day!
        key = String(format: "%04d-%02d-%02d", year, month, day)
        weekday = "星期" + ["日","一","二","三","四","五","六"][parts.weekday! - 1]
        // Resolve the local civil date at noon in China to avoid a day offset abroad.
        var lunar = Calendar(identifier: .chinese)
        let china = TimeZone(identifier: "Asia/Shanghai")!
        lunar.timeZone = china
        let noon = Self.calendar(china).date(from: DateComponents(year: year, month: month, day: day, hour: 12))!
        let l = lunar.dateComponents([.month,.day,.isLeapMonth], from: noon)
        let moons = ["","正","二","三","四","五","六","七","八","九","十","冬","腊"]
        let m = (l.isLeapMonth == true ? "闰" : "") + moons[l.month!] + "月"
        let d = l.day!
        let sub = d == 10 ? "初十" : d == 20 ? "二十" : d == 30 ? "三十" :
            ["初","十","廿"][d / 10] + Self.numbers[d % 10]
        moon = "农历" + m + sub
        let origin = cal.date(from: DateComponents(year: 2026, month: 12, day: 31))!
        let n = cal.dateComponents([.day], from: origin, to: cal.startOfDay(for: date)).day!
        func index(_ count: Int) -> Int { (n % count + count) % count }
        entry = entries[index(entries.count)]
        artwork = entry.artwork
    }
}

enum CalendarFailure: LocalizedError {
    case message(String)
    var errorDescription: String? {
        switch self { case .message(let msg): return msg }
    }
}

struct Almanac {
    let root: URL
    let entries: [Entry]
    let gallery: ArtStore
    let selection: CalendarTheme
    init(root: URL, selection: CalendarTheme = .mao, gallery: ArtStore? = nil) throws {
        self.gallery = gallery ?? ArtStore.forDisplay(root: root)
        self.selection = selection
        self.root = root
        let data = try Data(contentsOf: root.appendingPathComponent(selection == .mao ? "quotes.json" : "songs.json"))
        entries = try JSONDecoder().decode([Entry].self, from: data)
        guard entries.count == 366, entries.allSatisfy({ !$0.text.isEmpty && !$0.source.isEmpty && $0.lines.joined() == $0.text && !$0.artwork.isEmpty }) else {
            throw CalendarFailure.message("语录文件为空或有缺项。")
        }
    }
    func page(_ date: Date = Date()) -> Leaf { Leaf(date, entries: entries) }
}
