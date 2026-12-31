import CoreGraphics
import Foundation

// Rebuild the Windows typography atlas from both calendars on a Mac.
// The JPEGs are not part of the transparent ink layer.
@main enum Typeset {
    static func main() throws {
        let root = URL(fileURLWithPath:"Resources")
        let cal = Leaf.calendar()
        let start = cal.date(from: DateComponents(year:2026,month:12,day:31,hour:12))!
        for theme in CalendarTheme.allCases {
            let book = try Almanac(root:root,selection:theme)
            let press = Press(book)
            let folder = theme == .jay ? "jay/" : ""
            let output = URL(fileURLWithPath:"build/layers/"+folder+"quotes")
            try FileManager.default.createDirectory(at:output,withIntermediateDirectories:true)
            var index = [[String:Any]]()
            for n in book.entries.indices {
                try autoreleasepool {
                    let page = book.page(cal.date(byAdding:.day,value:n,to:start)!)
                    precondition(page.key == page.entry.date)
                    let ed = Edition(art:page.artwork,tone:page.entry.tone)
                    let canvas = try press.render(page,width:2560,height:1440,layer:.excerpt)
                    guard let ink = canvas.cropping(to:CGRect(x:238,y:395,width:1040,height:466)) else {
                        throw CalendarFailure.message(page.key)
                    }
                    try Press.save(ink,to:output.appendingPathComponent("\(n).png"))
                    index.append(["art":page.artwork,"colors":ed.colors,"url":page.entry.url.absoluteString,"key":page.key])
                }
            }
            let data = try JSONSerialization.data(withJSONObject:index,options:[.sortedKeys])
            try data.write(to:URL(fileURLWithPath:"Windows/data/"+folder+"pages.json"),options:.atomic)
        }
    }
}
