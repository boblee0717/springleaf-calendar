import CryptoKit
import Foundation

struct UpdateRelease: Sendable {
    let version: String
    let notes: String
    let size: Int
    let sha256: String
    let envelope: Data
}

enum UpdateNetwork {
    private static let endpoint = "https://github.com/boblee0717/springleaf-calendar/releases/"
    private static let package = "SpringLeaf-macOS-arm64.zip"
    private static let maxManifest = 128 * 1024
    private static let maxPackage = 128 * 1024 * 1024

    enum Failure: LocalizedError {
        case incompatible, badKey, invalidManifest, invalidSignature, downgrade, wrongPackage, transport, integrity

        var errorDescription: String? {
            switch self {
            case .incompatible: return "自动更新仅适用于 Apple 芯片 Mac 和 macOS 14 及以上版本。"
            case .badKey: return "应用的更新公钥不可用，请检查安装包。"
            case .invalidManifest: return "更新清单格式不正确，请稍后重试。"
            case .invalidSignature: return "更新签名未通过验证，已停止更新。"
            case .downgrade: return "发布的版本比当前版本更早，已保留当前版本。"
            case .wrongPackage: return "未找到适用于这台 Mac 的安装包。"
            case .transport: return "暂时无法从 GitHub 获取更新，请稍后重试。"
            case .integrity: return "更新包校验失败，已保留当前版本。"
            }
        }
    }

    private struct Envelope: Decodable { let payload, signature: String }
    private struct Manifest: Decodable {
        struct Asset: Decodable { let file, sha256: String; let size: Int }
        let version, notes: String
        let assets: [String: Asset]
    }

    private static func compatible() throws {
        #if os(macOS) && arch(arm64)
        guard #available(macOS 14, *) else { throw Failure.incompatible }
        #else
        throw Failure.incompatible
        #endif
    }

    private static func base64(_ value: String) -> Data? {
        guard let data = Data(base64Encoded: value), data.base64EncodedString() == value else { return nil }
        return data
    }

    static func publicKey(in bundle: Bundle) throws -> Data {
        guard let file = bundle.url(forResource: "UpdateKey", withExtension: "txt") else { throw Failure.badKey }
        return try readKey(file)
    }

    static func readKey(_ file: URL) throws -> Data {
        guard let raw = try? String(contentsOf: file, encoding: .utf8),
              let key = base64(raw.trimmingCharacters(in: .whitespacesAndNewlines)),
              key.count == 32 else { throw Failure.badKey }
        return key
    }

    private static func components(_ version: String) throws -> [UInt32] {
        let parts = version.split(separator: ".", omittingEmptySubsequences: false)
        guard parts.count == 3 else { throw Failure.invalidManifest }
        return try parts.map { part in
            guard let n = UInt32(part), String(n) == part else { throw Failure.invalidManifest }
            return n
        }
    }

    static func check(current: String, publicKey: Data) async throws -> UpdateRelease? {
        try await check(current: current, publicKey: publicKey, mirror: LeafMirror.origin, protocols: nil)
    }

    static func check(current: String, publicKey: Data, mirror: URL?, protocols: [AnyClass]?) async throws -> UpdateRelease? {
        try compatible()
        let url = URL(string: endpoint + "latest/download/update.json")!
        return try await load(github: url, mirror: mirror?.appendingPathComponent("update.json"),
                              limit: maxManifest, archive: false, protocols: protocols) {
            try verify($0, current: current, publicKey: publicKey)
        }
    }

    static func verify(_ raw: Data, current: String, publicKey: Data) throws -> UpdateRelease? {
        try compatible()
        let installed = try components(current)
        guard let verifier = try? Curve25519.Signing.PublicKey(rawRepresentation: publicKey) else { throw Failure.badKey }
        guard raw.count <= maxManifest else { throw Failure.invalidManifest }
        let decoder = JSONDecoder()
        guard let envelope = try? decoder.decode(Envelope.self, from: raw),
              let payload = base64(envelope.payload), let signature = base64(envelope.signature),
              signature.count == 64 else { throw Failure.invalidManifest }
        // Verify exactly the published bytes, without re-serializing the JSON.
        guard verifier.isValidSignature(signature, for: payload) else { throw Failure.invalidSignature }
        guard let manifest = try? decoder.decode(Manifest.self, from: payload),
              !manifest.notes.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw Failure.invalidManifest
        }
        let latest = try components(manifest.version)
        guard let asset = manifest.assets["macos-arm64"], asset.file == package,
              (1...maxPackage).contains(asset.size), asset.sha256.utf8.count == 64,
              asset.sha256.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }) else {
            throw Failure.wrongPackage
        }
        if latest == installed { return nil }
        guard installed.lexicographicallyPrecedes(latest) else { throw Failure.downgrade }
        return UpdateRelease(version: manifest.version, notes: manifest.notes, size: asset.size, sha256: asset.sha256, envelope: raw)
    }

    static func download(_ release: UpdateRelease) async throws -> Data {
        try await download(release, mirror: LeafMirror.origin, protocols: nil)
    }

    static func download(_ release: UpdateRelease, mirror: URL?, protocols: [AnyClass]?) async throws -> Data {
        try compatible()
        _ = try components(release.version)
        guard (1...maxPackage).contains(release.size) else { throw Failure.wrongPackage }
        let url = URL(string: endpoint + "download/v\(release.version)/" + package)!
        let alternate = mirror?.appendingPathComponent("releases/v\(release.version)/" + package)
        return try await load(github: url, mirror: alternate, limit: release.size, archive: true, protocols: protocols) { bytes in
            guard bytes.count == release.size, bytes.starts(with: [0x50, 0x4B, 0x03, 0x04]),
                  SHA256.hash(data: bytes).map({ String(format:"%02x", $0) }).joined() == release.sha256 else {
                throw Failure.integrity
            }
            return bytes
        }
    }

    // Both hosts must satisfy the same signature and digest checks. A bad
    // mirror response must never become the accepted result or block GitHub.
    private static func load<T>(github: URL, mirror: URL?, limit: Int, archive: Bool,
                                protocols: [AnyClass]?, validate: (Data) throws -> T) async throws -> T {
        if let mirror, mirror.host != nil, allowed(mirror, mirror: mirror) {
            do {
                let bytes = try await fetch(mirror, mirror: mirror, limit: limit, archive: archive, protocols: protocols)
                return try validate(bytes)
            } catch {
                try Task.checkCancellation()
            }
        }
        let bytes = try await fetch(github, mirror: nil, limit: limit, archive: archive, protocols: protocols)
        return try validate(bytes)
    }

    static func allowed(_ url: URL, mirror: URL?) -> Bool {
        guard url.scheme == "https", url.user == nil, url.password == nil,
              let host = url.host?.lowercased(), !host.isEmpty else { return false }
        if let mirror {
            return host == mirror.host?.lowercased() && (url.port ?? 443) == (mirror.port ?? 443)
        }
        let hosts = ["github.com", "release-assets.githubusercontent.com",
                     "objects.githubusercontent.com", "github-releases.githubusercontent.com"]
        return (url.port == nil || url.port == 443) && hosts.contains(host)
    }

    private static func fetch(_ url: URL, mirror: URL?, limit: Int, archive: Bool, protocols: [AnyClass]?) async throws -> Data {
        try Task.checkCancellation()
        let settings = URLSessionConfiguration.ephemeral
        settings.httpShouldSetCookies = false
        settings.httpCookieStorage = nil
        settings.urlCredentialStorage = nil
        settings.urlCache = nil
        settings.waitsForConnectivity = false
        settings.timeoutIntervalForRequest = archive ? 30 : 15
        settings.timeoutIntervalForResource = archive ? 300 : 45
        if let protocols { settings.protocolClasses = protocols }
        let transfer = ReleaseTransfer(limit: limit, archive: archive, mirror: mirror)
        let session = URLSession(configuration: settings, delegate: transfer, delegateQueue: nil)
        defer { session.invalidateAndCancel() }
        let result: Data = try await withTaskCancellationHandler {
            try await withCheckedThrowingContinuation { c in
                transfer.continuation = c
                let task = session.dataTask(with: ReleaseTransfer.request(url))
                task.resume()
                if Task.isCancelled { task.cancel() }
            }
        } onCancel: {
            session.getAllTasks { $0.forEach { $0.cancel() } }
        }
        try Task.checkCancellation()
        return result
    }
}

/// Each session has its own serial delegate queue. The response is bounded
/// while it arrives, even if the server sends no Content-Length.
private final class ReleaseTransfer: NSObject, URLSessionDataDelegate, @unchecked Sendable {
    private let limit: Int
    private let archive: Bool
    private let mirror: URL?
    private var redirects = 0
    private var bytes = Data()
    private var failure: UpdateNetwork.Failure?
    private var accepted = false
    var continuation: CheckedContinuation<Data, Error>?

    init(limit: Int, archive: Bool, mirror: URL?) {
        self.mirror = mirror
        self.limit = limit
        self.archive = archive
    }

    static func request(_ url: URL) -> URLRequest {
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData)
        request.setValue("identity", forHTTPHeaderField: "Accept-Encoding")
        return request
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        redirects += 1
        guard redirects <= 5, let url = request.url, UpdateNetwork.allowed(url, mirror: mirror) else {
            failure = .transport
            completionHandler(nil)
            return
        }
        // Rebuild the GET so no headers can carry across origins.
        completionHandler(Self.request(url))
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, didReceive challenge: URLAuthenticationChallenge,
                    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
        let trust = challenge.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust
        completionHandler(trust ? .performDefaultHandling : .cancelAuthenticationChallenge, nil)
    }

    func urlSession(_ session: URLSession, dataTask: URLSessionDataTask, didReceive response: URLResponse,
                    completionHandler: @escaping (URLSession.ResponseDisposition) -> Void) {
        guard failure == nil, let http = response as? HTTPURLResponse, http.statusCode == 200,
              let url = http.url, UpdateNetwork.allowed(url, mirror: mirror) else {
            failure = .transport
            completionHandler(.cancel)
            return
        }
        let length = response.expectedContentLength
        guard length <= Int64(limit), !archive || length < 0 || length == Int64(limit) else {
            failure = archive ? .integrity : .invalidManifest
            completionHandler(.cancel)
            return
        }
        accepted = true
        completionHandler(.allow)
    }

    func urlSession(_ session: URLSession, dataTask: URLSessionDataTask, didReceive data: Data) {
        guard accepted, data.count <= limit - bytes.count else {
            failure = archive ? .integrity : .invalidManifest
            dataTask.cancel()
            return
        }
        bytes.append(data)
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, didCompleteWithError error: Error?) {
        defer { continuation = nil }
        if let failure { continuation?.resume(throwing: failure) }
        else if error != nil || !accepted { continuation?.resume(throwing: UpdateNetwork.Failure.transport) }
        else { continuation?.resume(returning: bytes) }
    }
}
