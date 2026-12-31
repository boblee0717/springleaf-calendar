import Foundation
import CoreGraphics
import ImageIO
func rgb(_ path: String) -> [UInt8] {
    let url = URL(fileURLWithPath:path)
    guard let data=CGImageSourceCreateWithURL(url as CFURL,nil),
          let img=CGImageSourceCreateImageAtIndex(data,0,nil),
          img.width==1280 && img.height==720,
          let ctx=CGContext(data:nil,width:img.width,height:img.height,bitsPerComponent:8,bytesPerRow:img.width*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue) else {exit(1)}
    ctx.draw(img,in:CGRect(x:0,y:0,width:img.width,height:img.height))
    return Array(UnsafeBufferPointer(start:ctx.data!.assumingMemoryBound(to: UInt8.self), count:img.width*img.height*4))
}
let a=rgb(CommandLine.arguments[1]),b=rgb(CommandLine.arguments[2])
var total=0, large=0,top=0
for i in a.indices where i%4 != 3 {
    let e=abs(Int(a[i])-Int(b[i]))
    total+=e; top=max(top,e)
    if e>24 {large+=1}
}
let mean = Double(total)/Double(1280*720*3)
print("sRGB delta",mean,"peak",top,"samples >24",large)
guard mean < 3 && large < 25000 else {exit(2)}
