import Foundation
@main enum Render {
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count >= 5 else { print("render yyyy-MM-dd width height image.jpg [saver]"); exit(2) }
        let book = try Almanac(root: URL(fileURLWithPath: "Resources"), selection: args.contains("jay") ? .jay : .mao)
        let press = Press(book)
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd"
        let leaf = book.page(f.date(from: args[1])!)
        let img = try press.render(leaf, width: Int(args[2])!, height: Int(args[3])!,
                                   saverStep: args.contains("saver") ? 0 : nil)
        try Press.save(img, to: URL(fileURLWithPath: args[4]))
        print(leaf.key, leaf.weekday, leaf.moon, leaf.entry.source, leaf.artwork, img.width, img.height)
    }
}
