// Run from the project root: swift -module-cache-path build/ModuleCache Tools/Header.swift
// Export small pieces of the date illustration, not font files or entire pages.
import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

let destination = URL(fileURLWithPath: "Windows/data/header", isDirectory: true)
try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: true)
let scale: CGFloat = 1.44
let side = 4096
let ctx = CGContext(data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: side,
                    space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
ctx.setShouldAntialias(true)
ctx.setShouldSmoothFonts(false)
let white = CGColor(gray: 1, alpha: 1)
ctx.setFillColor(white)
var x = 0, y = 0, row = 0
var frames = [String: [Int]]()
var stampLeft = [0]

// Local coordinates are relative to the top-left edge, in 1000-high design units.
func tile(_ key: String, _ w: Int, _ h: Int, draw: () -> Void) {
    if x + w > side { x = 0; y += row; row = 0 }
    precondition(frames[key] == nil && y + h <= side)
    frames[key] = [x, y, w, h]
    ctx.saveGState()
    ctx.translateBy(x: CGFloat(x), y: CGFloat(side - y))
    ctx.scaleBy(x: scale, y: scale)
    draw()
    ctx.restoreGState()
    x += w
    row = max(row,h)
}

@discardableResult
func line(_ str: String, _ font: String, _ pts: CGFloat, _ cx: CGFloat, _ cy: CGFloat,
          spacing: CGFloat = 0, centered: Bool = true, maxWidth: CGFloat = .greatestFiniteMagnitude) -> CGFloat {
    let attrs: [NSAttributedString.Key:Any] = [
        .init(kCTFontAttributeName as String): CTFontCreateWithName(font as CFString, pts, nil),
        .init(kCTForegroundColorAttributeName as String): white,
        .init(kCTKernAttributeName as String): spacing
    ]
    let item = CTLineCreateWithAttributedString(NSAttributedString(string: str, attributes: attrs))
    let b = CTLineGetBoundsWithOptions(item, [.useGlyphPathBounds])
    let fit = min(1, maxWidth / max(1, b.width))
    ctx.saveGState()
    ctx.translateBy(x: cx / scale, y: -cy / scale)
    ctx.scaleBy(x: fit, y: fit)
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x: centered ? -b.midX : -b.minX, y: -b.midY)
    CTLineDraw(item, ctx)
    ctx.restoreGState()
    return fit * b.width
}

let song = "STSongti-SC-Black"
let yearFace = "Baskerville-SemiBold"
for day in 1...31 {
    tile("day\(day)", 416, 256) {
        let width = line(String(day), "BodoniSvtyTwoITCTT-Bold", 226, 4.56, 128.4, spacing: -10, centered: false)
        stampLeft.append(Int((2560 * 0.101 + (width + 24) * scale).rounded()))
    }
}
tile("stamp", 88, 216) {
    let r = CGRect(x: 4 / scale, y: -108.4 / scale - 71, width: 56, height: 142)
    ctx.addPath(CGPath(roundedRect: r, cornerWidth: 4, cornerHeight: 4, transform: nil))
    ctx.fillPath()
}
let numbers = ["","一","二","三","四","五","六","七","八","九","十","十一","十二"]
for month in 1...12 {
    let label = numbers[month] + "月"
    tile("month\(month)", 88, 216) {
        for (i, char) in label.enumerated() {
            let offset = label.count == 3 ? CGFloat(i-1) * 40 : (CGFloat(i)-0.5)*52
            line(String(char), song, label.count == 3 ? 34 : 39, 4+28*scale, 108.4+offset*scale)
        }
    }
}
for (i, weekday) in ["日","一","二","三","四","五","六"].enumerated() {
    tile("week\(i)", 260, 86) {
        line("星期" + weekday, song, 48, 130, 42.84, spacing: 5.5)
    }
}
for year in 2020...2099 {
    tile("year\(year)", 260, 56) {
        line(String(year), yearFace, 34, 130, 28.08, spacing: 3.7)
        for offset: CGFloat in [-80,53] {
            ctx.fill(CGRect(x: 130 / scale + offset, y: -28.08 / scale - 0.75, width: 27, height: 1.5))
        }
    }
}
// Numeric fallback for dates beyond the lunar table.
for digit in 0...9 {
    tile("digit\(digit)", 32, 56) { line(String(digit), yearFace, 34, 16, 28.08) }
}

let zone = TimeZone(identifier: "Asia/Shanghai")!
var lunar = Calendar(identifier: .chinese)
var civil = Calendar(identifier: .gregorian)
lunar.timeZone = zone
civil.timeZone = zone
var date = civil.date(from: DateComponents(year: 2020, month: 1, day: 1, hour: 12))!
let end = civil.date(from: DateComponents(year: 2100, month: 1, day: 1, hour: 12))!
let names = ["","正","二","三","四","五","六","七","八","九","十","冬","腊"]
var table = Data()
while date < end {
    let l = lunar.dateComponents([.month, .day, .isLeapMonth], from: date)
    let leap = l.isLeapMonth == true, d = l.day!, m = l.month!
    // Each pair contains a month (add twelve for a leap month) and a day.
    let month = leap ? m + 12 : m
    table.append(UInt8(month))
    table.append(UInt8(d))
    let key = "moon\(month)-\(d)"
    if frames[key] == nil {
        let day = d == 10 ? "初十" : d == 20 ? "二十" : d == 30 ? "三十" :
            ["初","十","廿"][d / 10] + numbers[d % 10]
        let label = "农历" + (leap ? "闰" : "") + names[m] + "月" + day
        tile(key, 260, 50) {
            line(label, "STSongti-SC-Bold", 24, 130, 24.6, spacing: 1.5, maxWidth: 173)
        }
    }
    date = civil.date(byAdding: .day, value: 1, to: date)!
}
precondition(table.count == 2 * 29220 && frames.count > 500)
let mask = ctx.makeImage()!.cropping(to: CGRect(x:0, y:0, width:side, height:y+row))!
let out = CGImageDestinationCreateWithURL(destination.appendingPathComponent("mask.png") as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(out, mask, nil)
precondition(CGImageDestinationFinalize(out))
let index = try JSONSerialization.data(withJSONObject: ["frames":frames,"left":stampLeft], options:[.sortedKeys])
try index.write(to: destination.appendingPathComponent("index.json"), options: .atomic)
try table.write(to: destination.appendingPathComponent("lunar.bin"), options: .atomic)
print("Exported \(frames.count) date masks, \(mask.width)×\(mask.height), \(table.count/2) civil dates.")
