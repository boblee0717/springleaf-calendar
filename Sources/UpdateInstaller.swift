import AppKit
import CryptoKit
import Darwin

enum InstallIssue: LocalizedError {
    case invalid, mismatch, manual, restart, rollback(String)
    var errorDescription: String? {
        switch self {
        case .invalid: return "安装包校验失败，原版本仍可用。"
        case .mismatch: return "应用或屏保的身份、签名或版本不符，已停止更新。"
        case .manual: return "安装位置不可写，请手动安装已校验的更新包。"
        case .restart: return "新版本未能启动，已还原原版本。"
        case .rollback(let path): return "还原未完成，请保留备份并检查安装目录。备份位于 " + path
        }
    }
}

// The running, trusted executable acts as a short-lived helper. The only
// inputs crossing the pipe are the signed release envelope and ZIP bytes.
// There is no command-line interface to select an installation path or PID.
enum UpdateInstaller {
    static let argument = "--spring-leaf-handoff"
    static let appName = "朝夕画历.app"
    static let saverName = "朝夕画历.saver"
    private static let identifier = "local.springleaf.calendar"
    private static let fm = FileManager.default
    private static let maxEnvelope = 128 * 1024
    private static let maxZip = 128 * 1024 * 1024

    enum Result {
        case installed
        case manual(URL)
    }

    static func handoff(_ zip: Data, release: UpdateRelease) throws -> Result {
        guard let executable = Bundle.main.executableURL,
              release.envelope.count <= maxEnvelope, zip.count <= maxZip else { throw InstallIssue.invalid }
        let child = Process(), input = Pipe(), reply = Pipe()
        child.executableURL = executable
        child.arguments = [argument]
        child.standardInput = input
        child.standardOutput = reply
        child.standardError = FileHandle.nullDevice
        let writer = input.fileHandleForWriting
        // An early child exit must throw a normal write error, never terminate
        // the calendar process while it still owns the active desktop.
        guard fcntl(writer.fileDescriptor, F_SETNOSIGPIPE, 1) == 0 else { throw InstallIssue.invalid }
        try child.run()
        do {
            var length = UInt32(release.envelope.count).bigEndian
            try writer.write(contentsOf: withUnsafeBytes(of: &length) { Data($0) })
            try writer.write(contentsOf: release.envelope)
            try writer.write(contentsOf: zip)
            try writer.close()
        } catch {
            try? writer.close()
            throw InstallIssue.invalid
        }
        let result = String(decoding: reply.fileHandleForReading.readDataToEndOfFile(), as: UTF8.self)
        switch result {
        case "OK": return .installed
        case "MANUAL":
            let dir = try fm.url(for: .downloadsDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
            let file = dir.appendingPathComponent("SpringLeaf-\(release.version)-\(UUID().uuidString.prefix(8)).zip")
            try zip.write(to: file, options: .withoutOverwriting)
            return .manual(file)
        default: throw NSError(domain:"SpringLeafUpdate", code:1, userInfo:[NSLocalizedDescriptionKey:result.isEmpty ? "安装程序未能启动，请稍后重试。" : result])
        }
    }

    private static func readExactly(_ count: Int) throws -> Data {
        var bytes = Data()
        while bytes.count < count {
            guard let part = try FileHandle.standardInput.read(upToCount: min(1 << 20, count - bytes.count)),
                  !part.isEmpty else { throw InstallIssue.invalid }
            bytes.append(part)
        }
        return bytes
    }

    @MainActor static func receive() {
        let parent = getppid()
        let output = FileHandle.standardOutput
        func respond(_ message: String) {
            try? output.write(contentsOf: Data(message.utf8))
            try? output.close()
        }
        let app = Bundle.main.bundleURL
        guard let original = NSRunningApplication(processIdentifier: parent),
              original.bundleIdentifier == identifier,
              original.executableURL?.resolvingSymlinksInPath() == Bundle.main.executableURL?.resolvingSymlinksInPath(),
              let current = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String
        else { respond("安装请求来源不符。"); return }
        do {
            let length = try readExactly(4).reduce(0) { $0 * 256 + Int($1) }
            guard (1...maxEnvelope).contains(length),
                  let release = try UpdateNetwork.verify(readExactly(length), current: current,
                                                        publicKey: UpdateNetwork.publicKey(in: .main)),
                  (1...maxZip).contains(release.size) else { throw InstallIssue.invalid }
            let archive = try readExactly(release.size)
            let saver = fm.urls(for: .libraryDirectory, in: .userDomainMask)[0]
                .appendingPathComponent("Screen Savers").appendingPathComponent(saverName)
            guard getppid() == parent else { return }
            let change = try install(archive, release: release, at: app, saver: saver, current: current)
            respond("OK")
            // Wait for the old app to leave LaunchServices before reopening it.
            for _ in 0..<300 {
                if getppid() != parent { break }
                Thread.sleep(forTimeInterval: 0.05)
            }
            do {
                guard getppid() != parent else { throw InstallIssue.restart }
                try run("/usr/bin/open", [app.path, "--args", "--preview"])
                change.discard()
            } catch {
                do {
                    try change.rollback()
                    if getppid() != parent {
                        try run("/usr/bin/open", [app.path, "--args", "--preview", "--update-restored"])
                    }
                } catch { NSLog("朝夕画历更新失败 %@", error.localizedDescription) }
            }
        } catch InstallIssue.manual { respond("MANUAL") }
        catch { respond(error.localizedDescription) }
    }

    private static func run(_ path: String, _ args: [String]) throws {
        let process = Process()
        process.executableURL = URL(fileURLWithPath: path)
        process.arguments = args
        process.standardOutput = FileHandle.nullDevice
        process.standardError = FileHandle.nullDevice
        try process.run()
        process.waitUntilExit()
        guard process.terminationStatus == 0 else { throw InstallIssue.invalid }
    }

    // The publisher produces small, non-ZIP64 ditto archives. Reject links,
    // out-of-tree entries and unexpected payloads before invoking ditto.
    static func checkArchive(_ data: Data) throws {
        let e = data.count - 22
        func u16(_ p: Int) -> Int { Int(data[p]) + Int(data[p+1]) * 256 }
        func u32(_ p: Int) -> Int { u16(p) + u16(p+2) * 65536 }
        guard e >= 0, u32(e) == 0x06054b50, u32(e+4) == 0, u16(e+20) == 0,
              u16(e+8) == u16(e+10), (1...4096).contains(u16(e+10)) else { throw InstallIssue.invalid }
        var p = u32(e+16), total = 0
        guard p + u32(e+12) == e else { throw InstallIssue.invalid }
        var names = Set<String>()
        for _ in 0..<u16(e+10) {
            guard p+46 <= e, u32(p)==0x02014b50 else { throw InstallIssue.invalid }
            let n = u16(p+28), local = u32(p+42), type = u16(p+40) & 0xf000
            total += u32(p+24)
            guard total <= 512*1024*1024, (type == 0x8000 || type == 0x4000),
                  p+46+n <= e, local+30+n <= e, u32(local)==0x04034b50,
                  u16(local+26)==n, u16(p+8) & 1 == 0,
                  data[(p+46)..<(p+46+n)] == data[(local+30)..<(local+30+n)],
                  let path = String(data: data[(p+46)..<(p+46+n)], encoding: .utf8),
                  path.hasPrefix(appName + "/"), !path.contains("\\"), !path.contains("\0"),
                  !path.split(separator: "/").contains(where: { $0 == ".." || $0 == "." }),
                  names.insert(path.lowercased()).inserted else { throw InstallIssue.invalid }
            p += 46 + n + u16(p+30) + u16(p+32)
        }
        guard p == e else { throw InstallIssue.invalid }
    }

    private static func validate(_ url: URL, version: String?, saver: Bool) throws {
        let path = url.appendingPathComponent("Contents/Info.plist")
        guard (try url.resourceValues(forKeys: [.isSymbolicLinkKey])).isSymbolicLink != true,
              let values = try PropertyListSerialization.propertyList(from: Data(contentsOf:path),
                       options:[],format:nil) as? [String:Any],
              values["CFBundleIdentifier"] as? String == identifier + (saver ? ".saver" : ""),
              values["CFBundleExecutable"] as? String == (saver ? "SpringLeafSaver" : "SpringLeaf"),
              let declared = values["CFBundleShortVersionString"] as? String,
              version == nil || declared == version
        else { throw InstallIssue.mismatch }
        try run("/usr/bin/codesign", ["--verify","--strict","--deep",url.path])
        if version != nil {
            guard Bundle(url:url)?.executableArchitectures?.contains(where:{ $0.int32Value == CPU_TYPE_ARM64 }) == true else {
                throw InstallIssue.mismatch
            }
            if let minimum = values["LSMinimumSystemVersion"] as? String {
                let os = ProcessInfo.processInfo.operatingSystemVersion
                let actual = "\(os.majorVersion).\(os.minorVersion).\(os.patchVersion)"
                guard actual.compare(minimum,options:.numeric) != .orderedAscending else { throw InstallIssue.mismatch }
            }
        }
    }

    // Atomic directory exchange keeps the previous complete bundle at the
    // staging path until both pieces are verified and the launch is accepted.
    struct Replacement {
        let installed, staged: URL
        func swap() throws {
            guard renamex_np(installed.path,staged.path,UInt32(RENAME_SWAP)) == 0 else {
                throw InstallIssue.manual
            }
        }
    }

    struct Change {
        var replacements = [Replacement]()
        var scratch = [URL]()
        func discard() {
            for dir in scratch { try? FileManager.default.removeItem(at:dir) }
        }
        func rollback() throws {
            for pair in replacements.reversed() {
                do { try pair.swap() }
                catch { throw InstallIssue.rollback(pair.staged.path) }
            }
            discard()
        }

        mutating func stage(near target: URL) throws -> URL {
            let dir = target.deletingLastPathComponent()
                .appendingPathComponent(".SpringLeaf-" + UUID().uuidString, isDirectory:true)
            do {
                try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:false,
                                                       attributes:[.posixPermissions:0o700])
            } catch { throw InstallIssue.manual }
            scratch.append(dir)
            return dir
        }
        mutating func replace(_ pair: Replacement) throws {
            try pair.swap()
            replacements.append(pair)
        }
    }

    static func install(_ archive: Data, release: UpdateRelease, at app: URL, saver: URL,
                        current: String) throws -> Change {
        guard archive.count == release.size,
              SHA256.hash(data:archive).map({ String(format:"%02x",$0) }).joined() == release.sha256
        else { throw InstallIssue.invalid }
        try checkArchive(archive)
        guard app.pathExtension == "app", !app.path.contains("/AppTranslocation/"),
              fm.isWritableFile(atPath:app.deletingLastPathComponent().path) else { throw InstallIssue.manual }
        try validate(app,version:current,saver:false)
        var change = Change()
        do {
            let stage = try change.stage(near:app)
            let zip = stage.appendingPathComponent("verified.zip")
            try archive.write(to:zip,options:.withoutOverwriting)
            try run("/usr/bin/ditto",["-x","-k",zip.path,stage.path])
            let next = stage.appendingPathComponent(appName)
            let bundled = next.appendingPathComponent("Contents/Resources/" + saverName)
            try validate(next,version:release.version,saver:false)
            try validate(bundled,version:release.version,saver:true)
            var companion: Replacement?
            if fm.fileExists(atPath:saver.path) {
                try validate(saver,version:nil,saver:true)
                let copy = try change.stage(near:saver).appendingPathComponent(saverName)
                try fm.copyItem(at:bundled,to:copy)
                try validate(copy,version:release.version,saver:true)
                companion = Replacement(installed:saver,staged:copy)
            }
            try change.replace(Replacement(installed:app,staged:next))
            if let companion { try change.replace(companion) }
            try validate(app,version:release.version,saver:false)
            if companion != nil { try validate(saver,version:release.version,saver:true) }
            return change
        } catch {
            try change.rollback()
            throw error
        }
    }
}
