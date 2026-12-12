import Foundation
import CoreGraphics
import CoreText

let a = CommandLine.arguments
let srcURL = URL(fileURLWithPath: a[1])
let dstURL = URL(fileURLWithPath: a[2])
let total = a.count > 3 ? (Int(a[3]) ?? 0) : 0

guard let doc = CGPDFDocument(srcURL as CFURL), let first = doc.page(at: 1) else {
    print("open fail"); exit(1)
}
var box = first.getBoxRect(.mediaBox)
guard let ctx = CGContext(dstURL as CFURL, mediaBox: &box, nil) else {
    print("ctx fail"); exit(2)
}
let black = CGColor(red: 0, green: 0, blue: 0, alpha: 1)

func line(_ s: String, size: CGFloat, font name: String) -> CTLine {
    let f = CTFontCreateWithName(name as CFString, size, nil)
    let attrs = [NSAttributedString.Key(kCTFontAttributeName as String): f]
    return CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: attrs))
}
func width(_ s: String, size: CGFloat, font name: String) -> CGFloat {
    var asc: CGFloat = 0, desc: CGFloat = 0, lead: CGFloat = 0
    return CGFloat(CTLineGetTypographicBounds(line(s, size: size, font: name), &asc, &desc, &lead))
}
func draw(_ s: String, x: CGFloat, y: CGFloat, size: CGFloat, font name: String) {
    ctx.textPosition = CGPoint(x: x, y: y)
    CTLineDraw(line(s, size: size, font: name), ctx)
}

let n = doc.numberOfPages
for i in 1...n {
    ctx.beginPDFPage(nil)
    ctx.drawPDFPage(doc.page(at: i)!)
    let w = box.width, h = box.height
    let y: CGFloat = 11
    ctx.setStrokeColor(black)
    ctx.setLineWidth(0.5)
    ctx.move(to: CGPoint(x: 14, y: y + 8))
    ctx.addLine(to: CGPoint(x: w - 14, y: y + 8))
    ctx.strokePath()
    ctx.setFillColor(black)
    let w1 = width("CS5222", size: 7.6, font: "Helvetica")
    draw("CS5222", x: 14, y: y, size: 7.6, font: "Helvetica")
    draw("· PPT 逐页精讲（中英对照·黑白高对比）", x: 14 + w1 + 2.2, y: y, size: 7.4, font: "PingFangSC-Regular")
    let right = "\(i) / \(total)"
    let wr = width(right, size: 7.6, font: "Helvetica")
    draw(right, x: w - 14 - wr, y: y, size: 7.6, font: "Helvetica")
    ctx.endPDFPage()
}
ctx.closePDF()
print("stamped \(n) pages")
