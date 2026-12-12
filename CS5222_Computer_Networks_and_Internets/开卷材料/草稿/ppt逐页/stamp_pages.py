
import pymupdf, sys
src, dst = sys.argv[1], sys.argv[2]
doc = pymupdf.open(src)
n = doc.page_count
for i, page in enumerate(doc, 1):
    w, h = page.rect.width, page.rect.height
    y = h - 11
    page.draw_line(pymupdf.Point(14, y - 8), pymupdf.Point(w - 14, y - 8), color=(0, 0, 0), width=0.5)
    x = 14
    page.insert_text(pymupdf.Point(x, y), "CS5222", fontsize=7.6, fontname="helv", color=(0, 0, 0))
    x += pymupdf.get_text_length("CS5222", fontname="helv", fontsize=7.6) + 2.2
    tail = "· PPT 逐页精讲（中英对照·黑白高对比）"
    page.insert_text(pymupdf.Point(x, y), tail, fontsize=7.4, fontname="china-s", color=(0, 0, 0))
    right = f"{i} / {n}"
    tw = pymupdf.get_text_length(right, fontname="helv", fontsize=7.6)
    page.insert_text(pymupdf.Point(w - 14 - tw, y), right, fontsize=7.6, fontname="helv", color=(0, 0, 0))
doc.save(dst, deflate=True, garbage=3)
print("stamped", dst, n)
