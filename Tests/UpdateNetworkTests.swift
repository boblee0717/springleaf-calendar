import CryptoKit
import Foundation

// All requests stay in this URLProtocol unless --live is explicitly supplied.
private final class UpdateFixture: URLProtocol, @unchecked Sendable {
    static var body = Data()
    static var alternate: Data?
    static var status = 200
    static var declared: Int?
    static var requests = [String]()

    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func stopLoading() {}
    override func startLoading() {
        let url = request.url!
        precondition(request.httpMethod == "GET" && url.scheme == "https")
        precondition(request.value(forHTTPHeaderField:"Authorization") == nil && request.value(forHTTPHeaderField:"Cookie") == nil)
        Self.requests.append(url.absoluteString)
        let content = url.host == "mirror.example.org" ? Self.alternate ?? Self.body : Self.body
        let headers = Self.declared.map { ["Content-Length":String($0)] } ?? [:]
        let response = HTTPURLResponse(url:url,statusCode:Self.status,httpVersion:"HTTP/1.1",headerFields:headers)!
        client!.urlProtocol(self,didReceive:response,cacheStoragePolicy:.notAllowed)
        client!.urlProtocol(self,didLoad:content.prefix(3))
        client!.urlProtocol(self,didLoad:content.dropFirst(3))
        client!.urlProtocolDidFinishLoading(self)
    }
}

@main private enum UpdateNetworkTests {
    typealias Stub = UpdateFixture
    typealias Problem = UpdateNetwork.Failure
    static let key = Curve25519.Signing.PrivateKey()
    static let pub = key.publicKey.rawRepresentation
    static let zip = Data([0x50, 0x4b, 3, 4, 10, 0, 0, 0])
    static let hash = SHA256.hash(data:zip).map { String(format:"%02x",$0) }.joined()
    static let archive = "SpringLeaf-macOS-arm64.zip"
    static let mirror = URL(string:"https://mirror.example.org")!
    static let git = "https://github.com/boblee0717/springleaf-calendar/releases/"

    static func manifest(version: String = "2.10.0", file: String = archive, size: Int = zip.count,
                         sha: String = hash, platform: String = "macos-arm64") throws -> Data {
        let payload = try JSONSerialization.data(withJSONObject:[
            "version":version,"notes":"新增插画\n更新屏保",
            "assets":[platform:["file":file,"size":size,"sha256":sha]]
        ])
        return try JSONSerialization.data(withJSONObject:[
            "payload":payload.base64EncodedString(),
            "signature":try key.signature(for:payload).base64EncodedString()
        ])
    }

    static func rejected(_ expected: Problem, _ action: () async throws -> Void) async throws {
        do {
            try await action()
            fatalError("Unexpected success instead of \(expected)")
        } catch let value as Problem {
            precondition(value == expected, "Unexpected error \(value), wanted \(expected)")
        }
    }

    static func check(_ version: String = "2.9.9", via url: URL? = nil) async throws -> UpdateRelease? {
        try await UpdateNetwork.check(current:version, publicKey:pub, mirror:url, protocols:[Stub.self])
    }

    static func main() async throws {
        if CommandLine.arguments.contains("--live") {
            let key = try UpdateNetwork.readKey(URL(fileURLWithPath:"Resources/UpdateKey.txt"))
            guard let release = try await UpdateNetwork.check(current:"0.0.0",publicKey:key) else { exit(2) }
            print("PASS verified release", release.version, release.size)
            if CommandLine.arguments.contains("--download") {
                let bytes = try await UpdateNetwork.download(release)
                print("PASS verified package", bytes.count, release.sha256)
            }
            return
        }
        let signed = try manifest()
        Stub.body = signed
        guard let update = try await check() else { exit(3) }
        precondition(update.version == "2.10.0" && update.notes.contains("屏保") && update.envelope == signed)
        precondition(Stub.requests == [git + "latest/download/update.json"])
        let same = try await check("2.10.0")
        precondition(same == nil)
        try await rejected(.downgrade) { _ = try await check("3.0.0") }
        try await rejected(.badKey) { _ = try UpdateNetwork.verify(signed,current:"2.0.0",publicKey:Data()) }
        try await rejected(.invalidSignature) {
            let foreign = Curve25519.Signing.PrivateKey()
            _ = try UpdateNetwork.verify(signed,current:"2.0.0",publicKey:foreign.publicKey.rawRepresentation)
        }
        var tampered = try JSONDecoder().decode([String:String].self, from:signed)
        tampered["payload"] = Data("{}".utf8).base64EncodedString()
        Stub.body = try JSONEncoder().encode(tampered)
        try await rejected(.invalidSignature) { _ = try await check() }
        for version in ["", "2", "2.3", "02.3.1", "2.3.1-beta", "2.9.10/../v3", "2.-1.5", "2.3.4.5", "2.3.4\n"] {
            Stub.body = try manifest(version:version)
            try await rejected(.invalidManifest) { _ = try await check() }
        }
        for value in try [manifest(file:"foo.zip"),manifest(platform:"windows-x64"),
                          manifest(size:0),manifest(size:-1),manifest(size:134_217_729),manifest(sha:hash.uppercased())] {
            Stub.body = value
            try await rejected(.wrongPackage) { _ = try await check() }
        }
        Stub.body = signed
        Stub.status = 404
        try await rejected(.transport) { _ = try await check() }
        Stub.status = 200
        Stub.declared = 131_073
        try await rejected(.invalidManifest) { _ = try await check() }
        Stub.declared = nil
        Stub.body = Data(repeating:32,count:131_073)
        try await rejected(.invalidManifest) { _ = try await check() }
        for target in ["https://github.com/ok", "https://release-assets.githubusercontent.com/ok"] {
            precondition(UpdateNetwork.allowed(URL(string:target)!,mirror:nil))
        }
        for target in ["http://github.com/file", "https://foo@github.com", "https://github.com:8888", "https://github.com.example.org"] {
            precondition(!UpdateNetwork.allowed(URL(string:target)!,mirror:nil))
        }
        precondition(!UpdateNetwork.allowed(URL(string:git)!,mirror:mirror))
        precondition(!UpdateNetwork.allowed(URL(string:"https://mirror.example.org:8443")!,mirror:mirror))
        Stub.requests = []
        Stub.body = signed
        Stub.alternate = try JSONEncoder().encode(tampered)
        let recovered = try await check(via:mirror)
        precondition(recovered?.version == update.version)
        precondition(Stub.requests == ["https://mirror.example.org/update.json", git+"latest/download/update.json"])
        Stub.requests = []
        Stub.alternate = nil
        _ = try await check(via:mirror)
        precondition(Stub.requests == ["https://mirror.example.org/update.json"])
        Stub.body = zip
        var bad = zip
        bad[6] ^= 1
        Stub.alternate = bad
        let bytes = try await UpdateNetwork.download(update,mirror:mirror,protocols:[Stub.self])
        precondition(bytes == zip)
        let path = "v2.10.0/" + archive
        precondition(Stub.requests.suffix(2) == ["https://mirror.example.org/releases/"+path,git+"download/"+path])
        for invalid in [bad,zip+Data([1]),zip.dropLast()] {
            Stub.body = invalid
            try await rejected(.integrity) { _ = try await UpdateNetwork.download(update,mirror:nil,protocols:[Stub.self]) }
        }
        print("PASS signed update, numeric version, architecture, bounded transfer, HTTPS origin, mirror fallback, ZIP length and SHA-256")
    }
}
