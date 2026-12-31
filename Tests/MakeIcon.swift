// Run from the project root: swift -module-cache-path build/ModuleCache Tests/MakeIcon.swift
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let root = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
let iconset = root.appendingPathComponent("build/Leaf.iconset")
try FileManager.default.createDirectory(at: iconset, withIntermediateDirectories: true)
let rgb = CGColorSpace(name: CGColorSpace.sRGB)!
func color(_ n: Int, _ alpha: CGFloat = 1) -> CGColor {
    CGColor(colorSpace: rgb, components: [CGFloat(n >> 16)/255,
        CGFloat((n >> 8) & 255)/255, CGFloat(n & 255)/255, alpha])!
}

func icon(_ px: Int) -> CGImage {
    let k = CGFloat(px)/1024
    let g = CGContext(data: nil, width: px, height: px, bitsPerComponent: 8, bytesPerRow: 0,
                      space: rgb, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    g.translateBy(x: 0, y: CGFloat(px))
    g.scaleBy(x: k, y: -k)
    g.setShouldAntialias(true)
    func gradient(_ shape: CGPath, _ colors: [Int], horizontal: Bool = false) {
        g.saveGState()
        g.addPath(shape)
        g.clip()
        let r = shape.boundingBoxOfPath
        let grad = CGGradient(colorsSpace: rgb, colors: colors.map { color($0) } as CFArray, locations: nil)!
        g.drawLinearGradient(grad, start: r.origin, end: CGPoint(x: horizontal ? r.maxX : r.minX,
            y: horizontal ? r.minY : r.maxY), options: [.drawsBeforeStartLocation, .drawsAfterEndLocation])
        g.restoreGState()
    }
    func fill(_ shape: CGPath, _ value: Int, _ alpha: CGFloat = 1) {
        g.addPath(shape)
        g.setFillColor(color(value, alpha))
        g.fillPath()
    }
    func stroke(_ shape: CGPath, _ value: Int, _ alpha: CGFloat, _ width: CGFloat) {
        g.addPath(shape)
        g.setLineWidth(width)
        g.setStrokeColor(color(value, alpha))
        g.strokePath()
    }
    func pill(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ radius: CGFloat) -> CGPath {
        CGPath(roundedRect: CGRect(x:x,y:y,width:w,height:h), cornerWidth: radius, cornerHeight: radius, transform: nil)
    }
    func page(_ dy: CGFloat) -> CGPath {
        let p = CGMutablePath()
        p.move(to: CGPoint(x: 372, y: 106))
        p.addLine(to: CGPoint(x: 652, y: 106))
        p.addCurve(to: CGPoint(x: 924, y: 370), control1: CGPoint(x: 853, y: 106), control2: CGPoint(x: 924, y: 176))
        p.addLine(to: CGPoint(x: 924, y: 629+dy))
        p.addCurve(to: CGPoint(x: 652, y: 893+dy), control1: CGPoint(x: 924, y: 824+dy), control2: CGPoint(x: 853, y: 893+dy))
        p.addLine(to: CGPoint(x: 372, y: 893+dy))
        p.addCurve(to: CGPoint(x: 100, y: 629+dy), control1: CGPoint(x: 171, y: 893+dy), control2: CGPoint(x: 100, y: 824+dy))
        p.addLine(to: CGPoint(x: 100, y: 370))
        p.addCurve(to: CGPoint(x: 372, y: 106), control1: CGPoint(x: 100, y: 176), control2: CGPoint(x: 171, y: 106))
        p.closeSubpath()
        return p
    }
    g.saveGState()
    g.setShadow(offset: CGSize(width: 0, height: -17*k), blur: 24*k, color: color(0x1e1310, 0.36))
    fill(page(36), 0x855639)
    g.restoreGState()
    for i in (1...3).reversed() {
        let sheet = page(CGFloat(12*i - 2))
        gradient(sheet, [0x977a53, 0xfde9bb, 0xe6cfaa, 0xffefcf, 0xa17244], horizontal: true)
        stroke(sheet, 0x774536, 0.44, 2)
    }
    let canvas = page(0)
    gradient(canvas, [0xffe6bd,0xfff3d6,0xffde99,0xffc86b])
    g.saveGState()
    g.addPath(canvas)
    g.clip()
    // Warm sun, faint rays and layered blue-green ridges of a period lithograph.
    let center = CGPoint(x: 506, y: 570)
    if px > 32 {
        for i in 0..<24 {
            let a = Double(i) * Double.pi/12
            let ray = CGMutablePath()
            ray.move(to: center)
            for offset in [-0.047, 0.047] {
                ray.addLine(to: CGPoint(x: center.x+610*cos(a+offset), y: center.y+610*sin(a+offset)))
            }
            ray.closeSubpath()
            fill(ray, 0xf6b851, 0.105)
        }
    }
    let sun = CGPath(ellipseIn: CGRect(x: 330, y: 394, width: 352, height: 352), transform: nil)
    gradient(sun, [0xe33922,0xf56224,0xffb539])
    func ridge(_ points: [(Int,Int)], _ colors: [Int]) {
        let p = CGMutablePath()
        p.move(to: CGPoint(x: 0,y: 1000))
        for (x,y) in points { p.addLine(to: CGPoint(x:x,y:y)) }
        p.addLine(to: CGPoint(x: 1024,y: 1000))
        p.closeSubpath()
        gradient(p, colors)
    }
    ridge([(0,510),(174,493),(280,570),(384,544),(470,594),(543,631),(618,585),(715,554),(841,490),(1024,453)], [0xb0b69b,0xf7d4a4,0xffc780])
    ridge([(0,538),(198,595),(285,636),(370,599),(483,644),(600,626),(687,556),(741,537),(811,460),(882,447),(1024,392)], [0x4b7775,0x91aaa0,0xc7c5a9])
    ridge([(0,470),(146,490),(192,517),(235,510),(347,604),(406,625),(467,680),(527,704),(604,671),(716,673),(884,644),(1024,542)], [0x346368,0x5b8985,0xa1b7a0])
    ridge([(0,775),(219,726),(354,746),(538,689),(604,628),(645,620),(757,545),(806,537),(914,482),(1024,504)], [0x1b4853,0x336871,0x749288])
    ridge([(0,559),(135,601),(242,638),(306,687),(402,721),(492,775),(601,798),(672,845),(874,885),(1024,873)], [0x193c44,0x275458,0x2b5552])
    ridge([(0,912),(315,903),(481,826),(580,756),(688,717),(746,676),(819,659),(943,558),(1024,554)], [0x143338,0x193a40,0x23464a])
    if px >= 64 {
        for (x,y,scale): (CGFloat,CGFloat,CGFloat) in [(742,403,1),(822,363,0.62),(690,448,0.53)] {
            g.saveGState()
            g.translateBy(x:x,y:y)
            g.scaleBy(x:scale,y:scale)
            let bird = CGMutablePath()
            bird.move(to: CGPoint(x:-52,y:-18))
            bird.addQuadCurve(to: CGPoint(x:0,y:-4), control: CGPoint(x:-23,y:-21))
            bird.addQuadCurve(to: CGPoint(x:44,y:-37), control: CGPoint(x:14,y:-34))
            bird.addQuadCurve(to: CGPoint(x:2,y:11), control: CGPoint(x:12,y:-23))
            bird.addQuadCurve(to: CGPoint(x:-52,y:-18), control: CGPoint(x:-16,y:-10))
            fill(bird, 0x392721)
            g.restoreGState()
        }
    }
    // Lacquered top strip and brass binding rings.
    gradient(pill(50,90,930,205,0), [0xe5442b,0xd53421,0xab2216])
    fill(pill(50,291,930,6,0),0x5b1b0f,0.45)
    fill(pill(50,297,930,4,0),0xfffaf0,0.85)
    if px >= 128 {
        stroke(canvas,0xfff6d5,0.42,8)
        stroke(canvas,0x34140f,0.4,2)
    }
    g.restoreGState()
    for x: CGFloat in [304,720] {
        let hole = pill(x-60,138,120,102,51)
        stroke(hole, 0xffd490, 0.5, 5)
        gradient(hole,[0x5b110b,0x91180c])
        let ring = pill(x-38,75,76,141,38)
        g.saveGState()
        g.setShadow(offset: CGSize(width: 0,height: -6*k), blur: 7*k, color: color(0x321209,0.52))
        gradient(ring,[0xb3732c,0xffcf72,0xfff0c2,0xffdd90,0xc2893f],horizontal:true)
        g.restoreGState()
        stroke(ring, 0x74421b, 0.64, 2.5)
        stroke(pill(x-34,79,68,133,34), 0xfff8dd, 0.6, 3)
    }
    return g.makeImage()!
}
func save(_ img: CGImage, to file: URL) {
    let output = CGImageDestinationCreateWithURL(file as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(output, img, nil)
    precondition(CGImageDestinationFinalize(output))
}
for points in [16,32,128,256,512] {
    for scale in [1,2] {
        let name = "icon_\(points)x\(points)" + (scale == 2 ? "@2x" : "") + ".png"
        save(icon(points*scale), to: iconset.appendingPathComponent(name))
    }
}
save(icon(512), to: root.appendingPathComponent("build/icon-preview.png"))
// Encode the macOS PNG icon family even in a headless build without IconServices.
func chunk(_ tag: String, _ content: Data) -> Data {
    var result = Data(tag.utf8)
    var count = UInt32(content.count + 8).bigEndian
    withUnsafeBytes(of: &count) { result.append(contentsOf: $0) }
    result.append(content)
    return result
}
var family = Data()
for (size, regular, retina) in [(16,"icp4","ic11"), (32,"icp5","ic12"), (128,"ic07","ic13"),
                                (256,"ic08","ic14"), (512,"ic09","ic10")] {
    for (suffix, tag) in [("",regular), ("@2x",retina)] {
        let src = iconset.appendingPathComponent("icon_\(size)x\(size)\(suffix).png")
        family.append(chunk(tag, try Data(contentsOf: src)))
    }
}
try chunk("icns", family).write(to: root.appendingPathComponent("Resources/AppIcon.icns"), options: .atomic)
