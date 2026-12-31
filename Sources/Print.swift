import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

private let rgb = CGColorSpace(name: CGColorSpace.sRGB)!
private func color(_ n: UInt32) -> CGColor {
    CGColor(colorSpace: rgb, components: [CGFloat(n >> 16)/255, CGFloat(n >> 8 & 255)/255, CGFloat(n & 255)/255, 1])!
}

private struct Ink {
    let ctx: CGContext
    let h: CGFloat
    let edition: Edition
    var black: CGColor { color(edition.colors[0]) }
    var red: CGColor { color(edition.colors[1]) }
    var brown: CGColor { color(edition.colors[2]) }
    var paper: CGColor { color(edition.colors[3]) }
    let song = "STSongti-SC-Black", body = "STSongti-SC-Bold", face = "BodoniSvtyTwoITCTT-Bold"

    func rule(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ height: CGFloat, _ tint: CGColor) {
        ctx.setFillColor(tint)
        ctx.fill(CGRect(x: x, y: h - y - height/2, width: w, height: height))
    }

    // Position the actual printed glyphs, ignoring the font's ascender padding.
    @discardableResult
    func line(_ str: String, _ font: String, _ pts: CGFloat, _ tint: CGColor,
              x: CGFloat, y: CGFloat, spacing: CGFloat = 0, centered: Bool = false,
              maxWidth: CGFloat = .greatestFiniteMagnitude) -> CGFloat {
        let style: [NSAttributedString.Key: Any] = [
            .init(kCTFontAttributeName as String): CTFontCreateWithName(font as CFString, pts, nil),
            .init(kCTForegroundColorAttributeName as String): tint,
            .init(kCTKernAttributeName as String): spacing
        ]
        let row = CTLineCreateWithAttributedString(NSAttributedString(string: str, attributes: style))
        let b = CTLineGetBoundsWithOptions(row, [.useGlyphPathBounds])
        let scale = min(1, maxWidth/max(1, b.width))
        ctx.saveGState()
        ctx.translateBy(x: x, y: h - y)
        ctx.scaleBy(x: scale, y: scale)
        ctx.textMatrix = .identity
        ctx.textPosition = CGPoint(x: centered ? -b.midX : -b.minX, y: -b.midY)
        CTLineDraw(row, ctx)
        ctx.restoreGState()
        return scale * b.width
    }

    func date(_ leaf: Leaf, at x: CGFloat, center y: CGFloat) {
        let dayWidth = line(String(leaf.day), face, 226, black, x: x, y: y, spacing: -10)
        let left = x + dayWidth + 24
        let stamp = CGRect(x: left, y: h - y - 71, width: 56, height: 142)
        ctx.setFillColor(red)
        ctx.addPath(CGPath(roundedRect: stamp, cornerWidth: 4, cornerHeight: 4, transform: nil))
        ctx.fillPath()
        let three = leaf.monthLabel.count == 3
        for (i, char) in leaf.monthLabel.enumerated() {
            let step: CGFloat = three ? 40 : 52
            let offset = (CGFloat(i) - (three ? 1 : 0.5)) * step
            line(String(char), song, three ? 34 : 39, paper, x: stamp.midX, y: y + offset, centered: true)
        }
        let mid = stamp.maxX + 121
        line(String(leaf.year), "Baskerville-SemiBold", 34, brown, x: mid, y: y-53, spacing: 3.7, centered: true)
        rule(mid-80, y-53, 27, 1.5, brown)
        rule(mid+53, y-53, 27, 1.5, brown)
        line(leaf.weekday, song, 48, red, x: mid, y: y+1, spacing: 5.5, centered: true)
        line(leaf.moon, body, 24, brown, x: mid, y: y+55, spacing: 1.5, centered: true, maxWidth: 173)
    }

    func excerpt(_ leaf: Leaf, x: CGFloat, top: CGFloat, width: CGFloat) {
        let lines = leaf.entry.lines
        let length = CGFloat(lines.map(\.count).max() ?? 1)
        let pts = min(lines.count == 2 ? 66 : (edition.music ? 67 : 57), width / max(1, length * 1.055 - 0.4))
        let step = pts * 1.36
        let y = top + (edition.music ? 70 : 96) - step * CGFloat(lines.count-1) / 2
        for (i, s) in lines.enumerated() {
            line(s, edition.font, pts, red, x: x, y: y + CGFloat(i)*step, spacing: pts*0.045, maxWidth: width)
        }
        let byline = y + CGFloat(lines.count-1)*step + pts*0.62 + 39
        let credit = leaf.entry.credit
        rule(x + 2, byline, 48, 2, brown)
        line(credit, body, edition.music ? 31 : 25.5, brown, x: x+68, y: byline, spacing: 1.3, maxWidth: width-70)
    }
}

final class Press {
    let gallery: ArtStore
    private var cached: (String, CGImage)?
    init(_ book: Almanac) { gallery = book.gallery }

    // All text, dates and credits stay local. A missing backdrop is the
    // only thing substituted. Never cache a substitute under the real ID.
    private func image(for page: Leaf) -> CGImage? {
        let name = page.artwork
        if let c = cached, c.0 == name { return c.1 }
        if let img = gallery.image(name) {
            cached = (name,img)
            return img
        }
        let fallback = page.entry.tone == "dark" ? "jay_night" :
            page.entry.tone == "light" ? "jay_rice" : "loushan"
        return gallery.image(fallback)
    }

    func printPage(_ leaf: Leaf, in ctx: CGContext, size: CGSize, saverStep: Int? = nil, layer: Layer = .complete) {
        guard size.width > 0 && size.height > 0 else { return }
        let ed = Edition(art: leaf.artwork, tone: leaf.entry.tone)
        ctx.saveGState()
        defer { ctx.restoreGState() }
        ctx.interpolationQuality = .high
        ctx.setShouldAntialias(true)
        ctx.setShouldSmoothFonts(false)
        let r = size.width / size.height
        let portrait = r < 1.20
        let unit = portrait ? size.width/900 : size.height/1000
        let w = size.width/unit, h = size.height/unit
        ctx.scaleBy(x: unit, y: unit)
        // Use one continuous painting. Keep the whole image at 16:9, crop only
        // the empty edges at laptop aspect ratios, and blend into the same sky
        // texture above or to the left on taller and wider displays.
        let artHeight = portrait ? min(w*1.06,h*0.54) : min(h,w/1.56)
        let artWidth = artHeight * 16/9
        let gap = w-artWidth
        let artX = gap * (portrait ? 0.93 : gap < 0 ? 0.68 : 1)
        if layer != .excerpt, let image = image(for: leaf) {
            let rect = CGRect(x: artX, y: 0, width: artWidth, height: artHeight)
            ctx.saveGState()
            let wide = artX > 0.01
            if wide || h-artHeight > 0.01,
               let sky = image.cropping(to: CGRect(x: 20, y: 20, width: 425, height: 240)),
               let blend = CGGradient(colorSpace: CGColorSpaceCreateDeviceGray(),
                                      colorComponents: [0,1,1,1], locations: [0,1], count: 2),
               let mask = CGContext(data: nil, width: wide ? 1024 : 1, height: wide ? 1 : 1024,
                                    bitsPerComponent: 8, bytesPerRow: 0,
                                    space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0) {
                ctx.draw(sky, in: CGRect(x:0,y:0,width:w,height:h))
                let start = wide ? CGPoint.zero : CGPoint(x:0, y:1024)
                let stop = wide ? CGPoint(x:155, y:0) : CGPoint(x:0, y:908)
                mask.drawLinearGradient(blend,start:start,end:stop,options:.drawsAfterEndLocation)
                if let alpha = mask.makeImage() { ctx.clip(to:rect,mask:alpha) }
            }
            let zoom = max(rect.width/CGFloat(image.width),rect.height/CGFloat(image.height))
            let dw = zoom*CGFloat(image.width), dh = zoom*CGFloat(image.height)
            ctx.clip(to: rect)
            ctx.draw(image,in:CGRect(x:rect.maxX-dw, y:rect.midY-dh/2,width:dw,height:dh))
            ctx.restoreGState()
            if ed.music && portrait {
                // A diffuse glow (or dusk) protects the type without any panel edge.
                let base = ed.dark ? color(0x081728) : color(0xfff8ed)
                let strength: CGFloat = ["jay_balloon","jay_coral","jay_piano","jay_north","jay_tea"].contains(ed.art) ? 0.75 : 0.43
                let stops = [base.copy(alpha:strength)!,base.copy(alpha:strength*0.63)!,base.copy(alpha:0)!]
                if let fade = CGGradient(colorsSpace:rgb,colors:stops as CFArray,locations:[0,0.50,1]) {
                    ctx.saveGState()
                    ctx.translateBy(x:w*(portrait ? 0.4 : 0.22),y:h*(portrait ? 0.79 : 0.69))
                    ctx.scaleBy(x:w*(portrait ? 0.8 : 0.41),y:h*0.54)
                    ctx.drawRadialGradient(fade,startCenter:.zero,startRadius:0,endCenter:.zero,endRadius:1,options:[])
                    ctx.restoreGState()
                }
            }
        } else if layer != .excerpt {
            // The paper colour contrasts with this edition’s type, including dark pages.
            ctx.setFillColor(color(ed.colors[3]))
            ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
        }
        if layer == .landscape { return }
        ctx.saveGState()
        if let step = saverStep {
            let angle = CGFloat(step) * .pi / 8
            ctx.translateBy(x: 15*sin(angle), y: 14*cos(angle))
        }
        if portrait {
            let scale = min(1.32, (h-artHeight+artHeight*0.12)/590)
            let top = (h - artHeight + artHeight*0.10 - scale*490)/2
            ctx.translateBy(x: (w - 555*scale)/2, y: h - top - 600*scale)
            ctx.scaleBy(x: scale, y: scale)
            let block = Ink(ctx: ctx, h: 600, edition: ed)
            block.date(leaf, at: 0, center: 78)
            block.excerpt(leaf, x: 0, top: 202, width: 568)
        } else {
            let scale = artHeight / 1000
            let left = max(w*0.071,artX * 0.53 + artWidth*0.101)
            let top = (h - artHeight) * 0.58
            ctx.translateBy(x: left, y: h - top - artHeight)
            ctx.scaleBy(x: scale, y: scale)
            let block = Ink(ctx: ctx, h: 1000, edition: ed)
            if layer != .excerpt { block.date(leaf, at: 0, center: 185) }
            block.excerpt(leaf, x: 1, top: 306, width: ed.width)
        }
        ctx.restoreGState()
        if saverStep != nil {
            ctx.setFillColor(CGColor(gray: 0, alpha: 0.105))
            ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
        }
    }

    func render(_ leaf: Leaf, width: Int, height: Int, saverStep: Int? = nil, layer: Layer = .complete) throws -> CGImage {
        guard (1...16384).contains(width), (1...16384).contains(height), width*height <= 70_000_000,
            let ctx = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                space: rgb, bitmapInfo: (layer == .excerpt ? CGImageAlphaInfo.premultipliedLast : .noneSkipLast).rawValue) else {
            throw CalendarFailure.message("无法创建 \(width) × \(height) 画布。")
        }
        printPage(leaf, in: ctx, size: CGSize(width: width, height: height), saverStep: saverStep, layer: layer)
        guard let result = ctx.makeImage() else { throw CalendarFailure.message("无法绘制日历。") }
        return result
    }

    static func save(_ image: CGImage, to url: URL, quality: Double = 0.95) throws {
        let data = NSMutableData()
        let format = url.pathExtension.lowercased() == "png" ? UTType.png : .jpeg
        guard let target = CGImageDestinationCreateWithData(data, format.identifier as CFString, 1, nil)
        else { throw CalendarFailure.message("图片编码器不可用。") }
        CGImageDestinationAddImage(target, image, [kCGImageDestinationLossyCompressionQuality: quality] as CFDictionary)
        guard CGImageDestinationFinalize(target), data.length > 0 else { throw CalendarFailure.message("图片保存失败。") }
        try (data as Data).write(to: url, options: .atomic)
    }
}
