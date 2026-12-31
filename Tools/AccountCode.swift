// Generate the public QR symbol from the official account's verified payload.
// Only the lossless generated PNG is bundled; the source screenshot is private.
import Foundation
import CoreImage
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let code=Data("http://weixin.qq.com/r/mp/sBK4oHXEGyhkrTHD90ei".utf8)
let filter=CIFilter(name:"CIQRCodeGenerator")!
filter.setValue(code,forKey:"inputMessage")
filter.setValue("H",forKey:"inputCorrectionLevel")
let raw=filter.outputImage!
let ci=CIContext(options:[.useSoftwareRenderer:true])
let img=ci.createCGImage(raw,from:raw.extent)!
let modules=img.width+8
let scale=16
let width=modules*scale
let ctx=CGContext(data:nil,width:width,height:width,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceGray(),bitmapInfo:0)!
ctx.setFillColor(gray:1,alpha:1)
ctx.fill(CGRect(x:0,y:0,width:width,height:width))
ctx.interpolationQuality = .none
ctx.setShouldAntialias(false)
ctx.draw(img,in:CGRect(x:4*scale,y:4*scale,width:img.width*scale,height:img.height*scale))
let payload=NSMutableData()
let dest=CGImageDestinationCreateWithData(payload,UTType.png.identifier as CFString,1,nil)!
CGImageDestinationAddImage(dest,ctx.makeImage()!,nil)
precondition(CGImageDestinationFinalize(dest))
for path in ["Resources/OfficialAccount.png","Windows/data/OfficialAccount.png"] {
    try (payload as Data).write(to: URL(fileURLWithPath:path), options: .atomic)
}
print("QR size",modules,"modules",width,"pixels")
