import Foundation
import ImageIO
import CryptoKit
import CoreGraphics

private func sha(_ data: Data) -> String {
    SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
}

private func jpeg(width: Int = 2560) -> Data {
    let ctx = CGContext(data: nil, width: width, height: 1440, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.setFillColor(CGColor(gray: 0.8, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: 1440))
    let bytes = NSMutableData()
    let target = CGImageDestinationCreateWithData(bytes, "public.jpeg" as CFString, 1, nil)!
    CGImageDestinationAddImage(target, ctx.makeImage()!, nil)
    precondition(CGImageDestinationFinalize(target))
    return bytes as Data
}

private final class Stub: URLProtocol, @unchecked Sendable {
    private static let lock = NSLock()
    private static var calls: [String: Int] = [:]
    static let good = jpeg()
    static let small = jpeg(width: 64)

    static func count(_ name: String) -> Int {
        lock.lock()
        defer { lock.unlock() }
        return calls[name] ?? 0
    }

    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func stopLoading() {}
    override func startLoading() {
        let url = request.url!
        let name = url.deletingPathExtension().lastPathComponent
        precondition((url.host == "raw.githubusercontent.com" || url.host == "mirror.example.org") && url.scheme == "https")
        precondition(request.value(forHTTPHeaderField:"Authorization") == nil &&
                     request.value(forHTTPHeaderField:"Cookie") == nil)
        Stub.lock.lock()
        Stub.calls[name,default:0] += 1
        let n = Stub.calls[name]!
        Stub.lock.unlock()
        var data = Stub.good
        var status = 200
        if url.host == "mirror.example.org" {
            precondition(url.path.hasPrefix("/art/") && url.pathComponents.count==4)
            if name=="badMirror" { data[22] ^= 1 }
        }
        switch name {
        case "offline": client!.urlProtocol(self,didFailWithError:URLError(.notConnectedToInternet)); return
        case "timeout": client!.urlProtocol(self,didFailWithError:URLError(.timedOut)); return
        case "retry" where n == 1: status = 503
        case "missing": status = 404
        case "redirect": status = 302
        case "wrongHash": data[42] ^= 1
        case "oversize": data.append(10)
        case "wrongShape": data = Stub.small
        default: break
        }
        let response = HTTPURLResponse(url:url,statusCode:status,httpVersion:"HTTP/1.1",
            headerFields:["Content-Type":"image/jpeg","Content-Length":"\(data.count)"])!
        client!.urlProtocol(self,didReceive:response,cacheStoragePolicy:.notAllowed)
        client!.urlProtocol(self,didLoad:data)
        client!.urlProtocolDidFinishLoading(self)
    }
}

@main private enum ArtStoreTests {
    static let fm = FileManager.default
    static let args = CommandLine.arguments
    static let tmp = fm.temporaryDirectory.appendingPathComponent("ArtTests-"+UUID().uuidString,isDirectory:true)

    static func run(_ name:String, on stores:[ArtStore], timeout: TimeInterval = 5) -> [Bool] {
        var results = [Bool]()
        for store in stores {
            store.request(name) { ok in
                precondition(Thread.isMainThread)
                results.append(ok)
            }
        }
        let until = Date(timeIntervalSinceNow:timeout)
        while results.count < stores.count && Date() < until {
            RunLoop.main.run(until:Date(timeIntervalSinceNow:0.01))
        }
        precondition(results.count == stores.count, "Missing callback: \(name)")
        return results
    }

    static func main() throws {
        try fm.createDirectory(at:tmp,withIntermediateDirectories:true)
        defer { try? fm.removeItem(at:tmp) }
        if args.dropFirst().first == "--live" {
            let root = URL(fileURLWithPath: ProcessInfo.processInfo.environment["SPRINGLEAF_RESOURCES"] ?? "Resources")
            let data = try Data(contentsOf:root.appendingPathComponent("gallery.json"))
            struct Manifest: Decodable {
                struct Item: Decodable { let bytes:Int }
                let items:[String:Item]
            }
            let candidates = try JSONDecoder().decode(Manifest.self,from:data).items
            let store = try ArtStore(root:root,cacheDirectory:tmp)
            guard let name = args.dropFirst(2).first ?? candidates.keys.sorted().first(where:{ !store.isAvailable($0) }),
                  candidates[name] != nil, !store.isAvailable(name),
                  run(name,on:[store],timeout:60) == [true] else {
                fputs("No remote-only asset or download failed.\n",stderr); exit(1)
            }
            let offline = try ArtStore(root:root,cacheDirectory:tmp,protocolClasses:[Stub.self])
            guard let image = offline.image(name), image.width == 2560, image.height == 1440,
                  run(name,on:[offline]) == [true],Stub.count(name) == 0 else {
                fputs("Restart did not reuse the cached JPEG.\n",stderr); exit(1)
            }
            print("PASS live JPEG -> verified disk cache -> offline restart",name,candidates[name]!.bytes)
            return
        }

        let art = tmp.appendingPathComponent("Art",isDirectory:true)
        try fm.createDirectory(at:art,withIntermediateDirectories:true)
        try Stub.good.write(to:art.appendingPathComponent("starter.jpg"))
        let url = tmp.appendingPathComponent("gallery.json")
        let prefix = "https://raw.githubusercontent.com/boblee0717/springleaf-calendar/"+String(repeating:"a",count:40)+"/art/"
        let names = ["starter","online","offline","timeout","missing","retry","redirect","wrongShape","wrongHash","oversize","rotate"]
        var items = [String:[String:Any]]()
        for key in names {
            let bytes = key == "wrongShape" ? Stub.small : Stub.good
            items[key] = ["sha256":sha(bytes),"bytes":bytes.count]
        }
        func manifest(_ base:String) throws {
            try JSONSerialization.data(withJSONObject:["baseURL":base,"items":items]).write(to:url)
        }
        func fixture(_ key:String) throws -> ArtStore {
            try ArtStore(root:tmp,cacheDirectory:tmp.appendingPathComponent(key,isDirectory:true),
                         protocolClasses:[Stub.self],retryDelay:0.01,mirror:nil)
        }
        items["badMirror"] = items["online"]
        items["goodMirror"] = items["online"]
        try manifest("https://example.org/art/")
        let invalid = try? fixture("bad")
        precondition(invalid == nil)
        try manifest(prefix)
        for bad in ["http://mirror.example.org","https://token@mirror.example.org","https://mirror.example.org/x","https://host.example?q=1","https://127.0.0.1"] { precondition(LeafMirror.parse(bad) == nil) }
        let mirror = LeafMirror.parse("https://mirror.example.org/")
        precondition(mirror != nil)
        for name in ["goodMirror","badMirror"] {
            let g=try ArtStore(root:tmp,cacheDirectory:tmp.appendingPathComponent(name),protocolClasses:[Stub.self],retryDelay:0.01,mirror:mirror)
            precondition(run(name,on:[g]) == [true] && Stub.count(name) == (name=="goodMirror" ? 1:2))
        }
        print("PASS configured HTTPS origin, mirror first, corrupted mirror recovery")
        let first = try fixture("shared")
        let second = try fixture("shared")
        precondition(first.isAvailable("starter") && run("starter",on:[first]) == [true] && Stub.count("starter") == 0)
        precondition(run("../unknown",on:[first]) == [false] && Stub.count("unknown") == 0)
        precondition(run("online",on:[first,second,first,second]) == [true,true,true,true])
        precondition(Stub.count("online") == 1 && second.isAvailable("online"))
        let corrupt = tmp.appendingPathComponent("shared/leaf-"+sha(Stub.good)+".jpg")
        var damaged = Stub.good
        damaged[100] ^= 1
        try damaged.write(to:corrupt)
        precondition(!first.isAvailable("online"))
        precondition(run("online",on:[second]) == [true] && Stub.count("online") == 2)
        let repaired = try Data(contentsOf:corrupt)
        precondition(repaired == Stub.good)
        for name in ["missing","redirect","wrongShape","wrongHash","oversize","offline","timeout"] {
            let store = try fixture(name)
            precondition(run(name,on:[store]) == [false] && !store.isAvailable(name))
            precondition(run(name,on:[store]) == [false])
            precondition(Stub.count(name) == (["offline","timeout"].contains(name) ? 2 : 1), "Retry count: \(name)")
        }
        let retry = try fixture("retry")
        precondition(run("retry",on:[retry]) == [true] && Stub.count("retry") == 2)

        let cache = tmp.appendingPathComponent("rotate",isDirectory:true)
        try fm.createDirectory(at:cache,withIntermediateDirectories:true)
        for i in 0..<62 {
            let file = cache.appendingPathComponent(String(format:"leaf-%064x.jpg",i))
            try Data([1]).write(to:file)
            try fm.setAttributes([.modificationDate:Date(timeIntervalSince1970:TimeInterval(i+1))],ofItemAtPath:file.path)
        }
        let keep = cache.appendingPathComponent("photo.jpg")
        try Data([1]).write(to:keep)
        let lru = try fixture("rotate")
        precondition(run("rotate",on:[lru]) == [true])
        let contents = try fm.contentsOfDirectory(atPath:cache.path)
        precondition(contents.count == 63 && contents.contains("photo.jpg") &&
                     !contents.contains(String(format:"leaf-%064x.jpg",0)) &&
                     contents.contains(String(format:"leaf-%064x.jpg",1)))
        print("PASS starter, coalescing, integrity, repair, timeout/backoff, retry, 62-file cache limit, main-thread callbacks")

        // If run in a repository checkout, also verify the actual bundled month.
        let root = URL(fileURLWithPath: ProcessInfo.processInfo.environment["SPRINGLEAF_RESOURCES"] ?? "Resources")
        if fm.fileExists(atPath:root.appendingPathComponent("gallery.json").path) {
            struct Row: Decodable { let artwork:String }
            struct Catalog: Decodable {
                struct Entry: Decodable { let bytes:Int }
                let items:[String: Entry]
            }
            let gallery = try JSONDecoder().decode(Catalog.self,from:Data(contentsOf:root.appendingPathComponent("gallery.json")))
            var startup = Set<String>(), all = Set<String>()
            for book in ["quotes.json","songs.json"] {
                let rows = try JSONDecoder().decode([Row].self,from:Data(contentsOf:root.appendingPathComponent(book)))
                precondition(rows.count == 366)
                startup.formUnion(rows.prefix(32).map(\.artwork))
                all.formUnion(rows.map(\.artwork))
            }
            let bundle = try ArtStore(root:root,cacheDirectory:tmp.appendingPathComponent("bundle"),protocolClasses:[Stub.self])
            let jpgs = try fm.contentsOfDirectory(at:root.appendingPathComponent("Art"),includingPropertiesForKeys:nil)
            let bundled = Set(jpgs.filter { $0.pathExtension == "jpg" }.map { $0.deletingPathExtension().lastPathComponent })
            precondition(Set(gallery.items.keys) == all && bundled == startup && bundled.count < all.count)
            for name in all { precondition(bundle.isAvailable(name) == bundled.contains(name), name) }
            print("PASS bundled JPEGs and calendar coverage",bundled.count,"of",all.count)
        }
    }
}
