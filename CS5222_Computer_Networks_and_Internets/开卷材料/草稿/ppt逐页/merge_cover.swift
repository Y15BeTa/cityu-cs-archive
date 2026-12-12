import Foundation
import PDFKit
let a = CommandLine.arguments
guard let old = PDFDocument(url: URL(fileURLWithPath: a[1])),
      let cover = PDFDocument(url: URL(fileURLWithPath: a[2])),
      let cp = cover.page(at: 0) else { print("open fail"); exit(1) }
if old.pageCount < 1 { print("empty"); exit(2) }
old.removePage(at: 0)
old.insert(cp, at: 0)
let out = URL(fileURLWithPath: a[3])
if !old.write(to: out) { print("write fail"); exit(3) }
print("merged pages \(old.pageCount)")
