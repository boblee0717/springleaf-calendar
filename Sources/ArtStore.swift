import Foundation
import CryptoKit
import ImageIO
import CoreGraphics

/// A signed-in GitHub session is never needed. Each build pins the gallery
/// commit, the exact sizes and the hashes of its immutable JPEGs.
final class ArtStore: @unchecked Sendable {
    private struct Item: Decodable {
        let sha256: String
        let bytes: Int
    }
    private struct Gallery: Decodable {
        let baseURL: String
        let items: [String: Item]
    }
    private let items: [String: Item]
    private let base: URL
    private let mirror: URL?
    private let starter: URL
    private let directory: URL
    private let protocols: [AnyClass]?
    private let retryDelay: TimeInterval
    private let fm = FileManager.default

    // Preview, export, and multiple saver views can request the same file.
    // Serialise bookkeeping only. Network I/O never holds a lock.
    private final class Transfers: @unchecked Sendable {
        let queue = DispatchQueue(label: "local.springleaf.calendar.art", qos: .utility)
        var pending: [URL: [(Bool) -> Void]] = [:]
        var cooldown: [URL: Date] = [:]
    }
    private static let transfers = Transfers()
    private static let limit = 62

    init(root: URL, cacheDirectory: URL? = nil, protocolClasses: [AnyClass]? = nil,
         retryDelay: TimeInterval = 1, mirror: URL? = LeafMirror.origin) throws {
        let manifest = try JSONDecoder().decode(Gallery.self,
            from: Data(contentsOf: root.appendingPathComponent("gallery.json")))
        guard manifest.baseURL.range(
            of: #"\Ahttps://raw\.githubusercontent\.com/boblee0717/springleaf-calendar/[A-Fa-f0-9]{40}/art/\z"#,
            options: .regularExpression) != nil,
            let base = URL(string: manifest.baseURL),
            !manifest.items.isEmpty,
            manifest.items.allSatisfy({ name, item in
                name.range(of: #"\A[A-Za-z0-9_-]{1,100}\z"#, options: .regularExpression) != nil &&
                item.sha256.range(of: #"\A[0-9a-f]{64}\z"#, options: .regularExpression) != nil &&
                (1...12_000_000).contains(item.bytes)
            }) else { throw CocoaError(.fileReadCorruptFile) }

        self.base = base
        self.mirror = mirror.flatMap { LeafMirror.parse($0.absoluteString) }
        items = manifest.items
        starter = root.appendingPathComponent("Art", isDirectory: true)
        directory = cacheDirectory ?? fm.urls(for: .cachesDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("local.springleaf.calendar/Art-v1", isDirectory: true)
        protocols = protocolClasses
        self.retryDelay = retryDelay
    }

    // A broken catalogue disables ALL file lookups and downloads. Never
    // recover by opening unverified files, even in the bundled Art folder.
    private init(disabledAt root: URL) {
        items = [:]
        base = root
        starter = root
        directory = root
        mirror = nil
        protocols = nil
        retryDelay = 0
    }

    static func forDisplay(root: URL) -> ArtStore {
        do { return try ArtStore(root: root) }
        catch {
            NSLog("朝夕画历：插画清单不可用，暂用纯色背景。")
            return ArtStore(disabledAt: root)
        }
    }

    func contains(_ name: String) -> Bool { items[name] != nil }

    private func cached(_ item: Item) -> URL {
        directory.appendingPathComponent("leaf-\(item.sha256).jpg")
    }

    private func decode(_ data: Data, item: Item) -> CGImage? {
        guard data.count == item.bytes,
              data.starts(with: [0xff, 0xd8]),
              SHA256.hash(data: data).map({ String(format: "%02x", $0) }).joined() == item.sha256,
              let src = CGImageSourceCreateWithData(data as CFData, nil),
              CGImageSourceGetStatus(src) == .statusComplete,
              let props = CGImageSourceCopyPropertiesAtIndex(src, 0, nil) as? [String: Any],
              props[kCGImagePropertyPixelWidth as String] as? Int == 2560,
              props[kCGImagePropertyPixelHeight as String] as? Int == 1440
        else { return nil }
        return CGImageSourceCreateImageAtIndex(src, 0, nil)
    }

    private func read(_ file: URL, item: Item) -> CGImage? {
        guard let a = try? fm.attributesOfItem(atPath: file.path),
              a[.type] as? FileAttributeType == .typeRegular,
              a[.size] as? Int == item.bytes,
              let data = try? Data(contentsOf: file) else { return nil }
        return decode(data, item: item)
    }

    /// A local lookup never starts a download or blocks on the network.
    func image(_ name: String) -> CGImage? {
        guard let item = items[name] else { return nil }
        if let image = read(starter.appendingPathComponent("\(name).jpg"), item: item) {
            return image
        }
        let file = cached(item)
        guard let image = read(file, item: item) else { return nil }
        // The image is immutable. Its mtime records recency, not freshness.
        try? fm.setAttributes([.modificationDate: Date()], ofItemAtPath: file.path)
        return image
    }

    func isAvailable(_ name: String) -> Bool {
        image(name) != nil
    }

    func request(_ name: String, completion: @escaping (Bool) -> Void) {
        let state = Self.transfers
        state.queue.async { [self] in
            guard let item = items[name] else {
                DispatchQueue.main.async { completion(false) }
                return
            }
            let file = cached(item)
            if state.pending[file] != nil {
                state.pending[file]?.append(completion)
                return
            }
            if isAvailable(name) {
                DispatchQueue.main.async { completion(true) }
                return
            }
            if let retry = state.cooldown[file], retry > Date() {
                DispatchQueue.main.async { completion(false) }
                return
            }
            state.pending[file] = [completion]
            fetch(name, item: item, retry: true, fromMirror: mirror != nil)
        }
    }

    private func fetch(_ name: String, item: Item, retry: Bool, fromMirror: Bool = false) {
        let state = Self.transfers
        let commit = base.deletingLastPathComponent().lastPathComponent
        let source = fromMirror ? mirror?.appendingPathComponent("art/\(commit)") : nil
        let url = (source ?? base).appendingPathComponent("\(name).jpg")
        let file = cached(item)
        ArtDownload(limit: item.bytes) { [self] data, transient in
            state.queue.async { [self] in
                if fromMirror, data.flatMap({ decode($0, item:item) }) == nil {
                    fetch(name, item:item, retry:true)
                    return
                }
                if retry && transient {
                    state.queue.asyncAfter(deadline: .now() + retryDelay) { [self] in
                        fetch(name, item: item, retry: false)
                    }
                    return
                }
                if let data, decode(data, item: item) != nil {
                    do {
                        try fm.createDirectory(at: directory, withIntermediateDirectories: true)
                        let a = try fm.attributesOfItem(atPath: directory.path)
                        guard a[.type] as? FileAttributeType == .typeDirectory else {
                            throw CocoaError(.fileWriteUnknown)
                        }
                        try data.write(to: file, options: .atomic)
                        trim(keeping: file)
                    } catch {
                        // A sandbox or a full disk must not interrupt the saver.
                        NSLog("朝夕画历：无法写入插画缓存，错误码 %ld", (error as NSError).code)
                    }
                }
                let ok = isAvailable(name)
                state.cooldown[file] = ok ? nil : Date().addingTimeInterval(30)
                let callbacks = state.pending.removeValue(forKey: file) ?? []
                DispatchQueue.main.async { callbacks.forEach { $0(ok) } }
            }
        }.start(url, protocols: protocols)
    }

    private func trim(keeping newest: URL) {
        let keys: Set<URLResourceKey> = [.isRegularFileKey, .isSymbolicLinkKey, .contentModificationDateKey]
        guard let files = try? fm.contentsOfDirectory(at: directory,
            includingPropertiesForKeys: Array(keys), options: [.skipsHiddenFiles]) else { return }
        let others: [(URL, Date)] = files.compactMap { url in
            guard url.lastPathComponent != newest.lastPathComponent,
                  url.lastPathComponent.range(of: #"\Aleaf-[a-f0-9]{64}\.jpg\z"#,
                                              options: .regularExpression) != nil,
                  let info = try? url.resourceValues(forKeys: keys),
                  info.isRegularFile == true, info.isSymbolicLink == false
            else { return nil }
            return (url, info.contentModificationDate ?? .distantPast)
        }
        for (url, _) in others.sorted(by: { $0.1 > $1.1 }).dropFirst(Self.limit - 1) {
            try? fm.removeItem(at: url)
        }
    }
}

/// One bounded, anonymous HTTPS transfer. Its session owns the delegate until
/// invalidation. The session's serial delegate queue protects the buffer.
private final class ArtDownload: NSObject, URLSessionDataDelegate, @unchecked Sendable {
    private let limit: Int
    private let finish: (Data?, Bool) -> Void
    private var buffer = Data()
    private var accepted = false
    private var blocked = false

    init(limit: Int, finish: @escaping (Data?, Bool) -> Void) {
        self.limit = limit
        self.finish = finish
    }

    func start(_ url: URL, protocols: [AnyClass]?) {
        let config = URLSessionConfiguration.ephemeral
        config.httpShouldSetCookies = false
        config.httpCookieStorage = nil
        config.urlCredentialStorage = nil
        config.urlCache = nil
        config.timeoutIntervalForRequest = 12
        config.timeoutIntervalForResource = 25
        config.waitsForConnectivity = false
        if let protocols { config.protocolClasses = protocols }
        let session = URLSession(configuration: config, delegate: self, delegateQueue: nil)
        var request = URLRequest(url: url)
        request.setValue("image/jpeg", forHTTPHeaderField: "Accept")
        request.setValue("identity", forHTTPHeaderField: "Accept-Encoding")
        session.dataTask(with: request).resume()
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        blocked = true
        completionHandler(nil)
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, didReceive challenge: URLAuthenticationChallenge,
                    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
        let trust = challenge.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust
        if !trust { blocked = true }
        completionHandler(trust ? .performDefaultHandling : .cancelAuthenticationChallenge, nil)
    }

    func urlSession(_ session: URLSession, dataTask: URLSessionDataTask, didReceive response: URLResponse,
                    completionHandler: @escaping (URLSession.ResponseDisposition) -> Void) {
        let status = (response as? HTTPURLResponse)?.statusCode ?? 0
        if !blocked, status == 200,
           response.expectedContentLength < 0 || response.expectedContentLength == Int64(limit) {
            accepted = true
            completionHandler(.allow)
        } else {
            if !(500...599).contains(status) && status != 408 { blocked = true }
            completionHandler(.cancel)
        }
    }

    func urlSession(_ session: URLSession, dataTask: URLSessionDataTask, didReceive data: Data) {
        guard accepted, !blocked, data.count <= limit - buffer.count else {
            blocked = true
            dataTask.cancel()
            return
        }
        buffer.append(data)
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, didCompleteWithError error: Error?) {
        defer { session.finishTasksAndInvalidate() }
        finish(accepted && !blocked && error == nil && buffer.count == limit ? buffer : nil,
               !blocked && (error != nil || !accepted || buffer.count != limit))
    }
}
