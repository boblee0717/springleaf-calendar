import Foundation
import CryptoKit

@main enum InstallerChecks {
    static let fm = FileManager.default

    static func run(_ command: String,_ args: [String]) throws {
        let p = Process()
        p.executableURL = URL(fileURLWithPath:command)
        p.arguments = args
        try p.run()
        p.waitUntilExit()
        precondition(p.terminationStatus == 0)
    }

    static func fixture(_ url: URL, version: String, saver: Bool) throws {
        let exe = saver ? "SpringLeafSaver" : "SpringLeaf"
        let contents = url.appendingPathComponent("Contents")
        let bin = contents.appendingPathComponent("MacOS")
        try fm.createDirectory(at:bin,withIntermediateDirectories:true)
        let info = ["CFBundleExecutable":exe, "CFBundleIdentifier":"local.springleaf.calendar" + (saver ? ".saver" : ""),
                    "CFBundlePackageType":saver ? "BNDL":"APPL", "CFBundleShortVersionString":version,
                    "CFBundleVersion":version, "LSMinimumSystemVersion":"14.0"]
        let xml = try PropertyListSerialization.data(fromPropertyList:info,format:.xml,options:0)
        try xml.write(to:contents.appendingPathComponent("Info.plist"))
        try fm.copyItem(at:URL(fileURLWithPath:CommandLine.arguments[0]),to:bin.appendingPathComponent(exe))
        if !saver {
            try fixture(contents.appendingPathComponent("Resources/朝夕画历.saver"),version:version,saver:true)
        }
        try run("/usr/bin/codesign",["--force","--sign","-",url.path])
    }

    static func version(_ url: URL) throws -> String {
        let xml = try Data(contentsOf:url.appendingPathComponent("Contents/Info.plist"))
        let p = try PropertyListSerialization.propertyList(from:xml,format:nil) as! [String:Any]
        return p["CFBundleShortVersionString"] as! String
    }

    static func release(_ zip: Data, version: String) throws -> UpdateRelease {
        let signer = Curve25519.Signing.PrivateKey()
        let asset: [String:Any] = ["file":"SpringLeaf-macOS-arm64.zip", "size":zip.count,
            "sha256":SHA256.hash(data:zip).map{String(format:"%02x",$0)}.joined()]
        let info: [String:Any] = ["version":version, "notes":"修复", "assets":["macos-arm64":asset]]
        let data = try JSONSerialization.data(withJSONObject:info)
        let envelope = try JSONSerialization.data(withJSONObject:[
            "payload":data.base64EncodedString(),"signature":signer.signature(for:data).base64EncodedString()])
        return try UpdateNetwork.verify(envelope,current:"1.0.0",publicKey:signer.publicKey.rawRepresentation)!
    }

    static func reject(_ check: () throws -> Void) {
        do { try check(); fatalError("accepted invalid installation") } catch {}
    }

    static func main() throws {
        let tmp = URL(fileURLWithPath:"build/installer-"+UUID().uuidString,isDirectory:true)
        try fm.createDirectory(at:tmp,withIntermediateDirectories:true)
        defer { try? fm.removeItem(at:tmp) }
        let app = tmp.appendingPathComponent("existing/朝夕画历.app")
        let saver = tmp.appendingPathComponent("existing/朝夕画历.saver")
        let payload = tmp.appendingPathComponent("new/朝夕画历.app")
        let file = tmp.appendingPathComponent("new.zip")
        try fixture(app,version:"1.0.0",saver:false)
        try fixture(saver,version:"1.0.0",saver:true)
        try fixture(payload,version:"2.3.0",saver:false)
        try run("/usr/bin/ditto",["-c","-k","--keepParent","--norsrc",payload.path,file.path])
        let zip = try Data(contentsOf:file)
        let verified = try release(zip,version:"2.3.0")
        let other = tmp.appendingPathComponent("other")
        try fm.createDirectory(at:other,withIntermediateDirectories:true)
        let marker = other.appendingPathComponent("keep.txt")
        try Data("keep".utf8).write(to:marker)
        func swap(_ data: Data, _ signed: UpdateRelease, target: URL) throws -> UpdateInstaller.Change {
            try UpdateInstaller.install(data,release:signed,at:app,saver:target,current:"1.0.0")
        }
        func assertOriginal() throws {
            let a = try version(app), s = try version(saver), saved = try String(contentsOf:marker,encoding:.utf8)
            precondition(a=="1.0.0" && s=="1.0.0" && saved=="keep")
        }
        try assertOriginal()
        reject { _ = try swap(Data(zip.dropLast()),verified,target:saver) }
        reject { _ = try swap(zip,release(zip,version:"2.3.1"),target:saver) }
        reject { _ = try swap(zip,verified,target:other) }
        let symlink = tmp.appendingPathComponent("unexpected.saver")
        try fm.createSymbolicLink(at:symlink,withDestinationURL:saver)
        reject { _ = try swap(zip,verified,target:symlink) }
        reject { try UpdateInstaller.checkArchive(Data(zip.dropLast(12))) }
        var unsafe = zip
        let literal = Data("朝夕画历.app/Contents/".utf8)
        var count = 0
        while let r = unsafe.range(of:literal) {
            unsafe.replaceSubrange(r.lowerBound..<r.lowerBound+3,with:Data("../".utf8))
            count += 1
        }
        precondition(count > 0)
        reject { try UpdateInstaller.checkArchive(unsafe) }
        try assertOriginal()
        let change = try swap(zip,verified,target:saver)
        let newApp = try version(app), newSaver = try version(saver)
        precondition(newApp=="2.3.0" && newSaver=="2.3.0")
        try change.rollback()
        try assertOriginal()
        let absent = tmp.appendingPathComponent("not-installed.saver")
        let mainOnly = try swap(zip,verified,target:absent)
        let after = try version(app)
        precondition(after=="2.3.0" && !fm.fileExists(atPath:absent.path))
        mainOnly.discard()
        if let real = CommandLine.arguments.dropFirst().first {
            try UpdateInstaller.checkArchive(Data(contentsOf:URL(fileURLWithPath:real)))
        }
        print("PASS signed preview ZIP, bounded archive paths, reject wrong version, wrong bundle and symlinks, update app + existing saver, undo both, omit uninstalled saver")
    }
}
