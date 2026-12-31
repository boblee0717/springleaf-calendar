import AppKit
import CryptoKit
import Foundation

/// A temporary library, the real preview model and a simulated desktop.
/// No wallpaper, preferences or calendar settings on this Mac are modified.
@main @MainActor enum LiveCalendar {
    static func pixels(_ image: CGImage) -> Data {
        let bytes = image.dataProvider!.data! as Data
        return Data(SHA256.hash(data:bytes))
    }
    static func main() throws {
        let fm = FileManager.default
        let dir = fm.temporaryDirectory.appendingPathComponent("LeafLive-" + UUID().uuidString, isDirectory:true)
        try fm.createDirectory(at: dir, withIntermediateDirectories:true)
        defer { try? fm.removeItem(at:dir) }
        let cache = dir.appendingPathComponent("cache",isDirectory:true)
        let root = URL(fileURLWithPath: "dist/朝夕画历.app/Contents/Resources/朝夕画历.saver/Contents/Resources")
        let store = try ArtStore(root:root,cacheDirectory:cache)
        let model = CalendarModel(resourceRoot:root,artwork:store)
        model.daily = false
        let day = Leaf.calendar().date(from: DateComponents(year:2027,month:1,day:31,hour:12))!
        model.show(day)
        model.select(.jay,checking:true)
        precondition(model.leaf.key == "2027-01-31" && model.artNote.isEmpty)
        precondition(!fm.fileExists(atPath: cache.path))
        model.move(1)
        let feb = model.previewDate
        let loading = pixels(model.picture!)
        let name = model.leaf.artwork
        precondition(model.leaf.key=="2027-02-01" && name=="v_fantasy_04" && !model.artNote.isEmpty)
        var current = dir.appendingPathComponent("seed.jpg")
        let screen = DisplayTarget(key:"fake",name:"test",width:1280,height:720,read:{current},set:{current=$0})
        let wall = Desktop(book:model.book,folder:dir.appendingPathComponent("wall"))
        try wall.apply(feb,to:[screen],force:false)
        precondition(current.lastPathComponent.contains("-offline-"))
        let until = Date().addingTimeInterval(60)
        while !model.artNote.isEmpty && Date()<until {
            RunLoop.main.run(until:Date().addingTimeInterval(0.05))
        }
        guard model.artNote.isEmpty && model.leaf.key == "2027-02-01" && store.isAvailable(name) &&
              pixels(model.picture!) != loading else {
            print("FAIL preview",model.artNote)
            exit(1)
        }
        guard !wall.confirmed(feb,on:[screen]) else {exit(2)}
        try wall.apply(feb,to:[screen],force:false)
        guard current.lastPathComponent.contains("-ready-"), wall.confirmed(feb,on:[screen]) else {exit(3)}
        let files = try fm.contentsOfDirectory(at:cache,includingPropertiesForKeys:nil)
        precondition(files.count==1)
        let other = try ArtStore(root:root,cacheDirectory:cache)
        let reopened = try Almanac(root:root,selection:.jay,gallery:other)
        let again = try Press(reopened).render(reopened.page(feb),width:1600,height:900)
        precondition(pixels(again)==pixels(model.picture!))
        try Press.save(again,to:URL(fileURLWithPath:"build/feb-01.jpg"))
        model.move(1)
        model.move(-2)
        RunLoop.main.run(until:Date().addingTimeInterval(0.6))
        let after = try fm.contentsOfDirectory(atPath:cache.path)
        precondition(after.count==1 && model.leaf.key=="2027-01-31" && model.artNote.isEmpty)
        print("PASS Jan 31 bundled → Feb 1 single download → preview refreshed → simulated wallpaper replaced → offline cache readback → fast scroll cancelled")
    }
}
