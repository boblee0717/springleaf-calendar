import Foundation

/// Opt in to an operator-controlled mirror by writing its HTTPS origin, one
/// line, to the theme's support directory. No path, userinfo, query or port.
enum LeafMirror {
    static func parse(_ value: String) -> URL? {
        let origin = value.trimmingCharacters(in:.whitespacesAndNewlines).lowercased()
        guard origin.count <= 262, origin.range(of: #"\Ahttps://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}/?\z"#,options:.regularExpression) != nil,
              let url = URL(string:origin), let host = url.host, host.count <= 253 else { return nil }
        return URL(string:"https://"+host)
    }

    static var origin: URL? {
        guard let root = FileManager.default.urls(for:.applicationSupportDirectory,in:.userDomainMask).first else { return nil }
        let file = root.appendingPathComponent("朝夕画历/mirror.txt")
        guard let attrs = try? FileManager.default.attributesOfItem(atPath:file.path),
              attrs[.type] as? FileAttributeType == .typeRegular, (attrs[.size] as? Int ?? 1025) <= 1024,
              let text = try? String(contentsOf:file,encoding:.utf8) else {return nil}
        return parse(text)
    }
}
