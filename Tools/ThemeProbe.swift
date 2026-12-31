import Foundation
import ScreenSaver
@main struct ThemeProbe {
    static func main() throws {
        guard ProcessInfo.processInfo.environment["SPRINGLEAF_THEME_TEST"] == "1",ThemeStore.key == "PreviewTestV21" else {exit(10)}
        switch CommandLine.arguments.last {
        case "clear": ThemeStore.defaults?.removeObject(forKey:ThemeStore.key)
        case "mao": try ThemeStore.save(.mao)
        case "jay": try ThemeStore.save(.jay)
        default: break
        }
        print(ThemeStore.read().rawValue)
    }
}
