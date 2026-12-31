import Foundation
import ScreenSaver

enum CalendarTheme: String, CaseIterable {
    case mao, jay
    var title: String { self == .mao ? "毛泽东语录" : "周杰伦" }
}

// Both executables use the macOS screensaver preferences domain, even if
// the desktop process has quit. The diagnostic never writes the live key.
enum ThemeStore {
    static let domain = "local.springleaf.calendar.saver"
    static let defaults = ScreenSaverDefaults(forModuleWithName:domain)
    static let key = ProcessInfo.processInfo.environment["SPRINGLEAF_THEME_TEST"] == "1" ? "PreviewTestV21" : "CalendarThemeV21"
    static func read() -> CalendarTheme {
        CalendarTheme(rawValue:defaults?.string(forKey:key) ?? "") ?? .mao
    }
    static func save(_ theme: CalendarTheme) throws {
        guard let defaults else { throw CalendarFailure.message("无法访问屏幕保护程序的偏好设置。") }
        defaults.set(theme.rawValue, forKey:key)
        _ = defaults.synchronize()
        guard read() == theme else { throw CalendarFailure.message("主题保存失败，请重试。") }
    }
}
