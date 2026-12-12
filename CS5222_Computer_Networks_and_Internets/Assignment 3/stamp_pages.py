
import pymupdf
src = "/Users/user/Documents/deepseek-harness/default-workspace/cs5222_a3/CS5222_Assignment3.pdf"
doc = pymupdf.open(src)
n = doc.page_count
for i, page in enumerate(doc, 1):
    w = page.rect.width
    h = page.rect.height
    page.insert_text((w/2 - 14, h - 24), f"{i} / {n}", fontsize=9, fontname="helv", color=(0.42, 0.45, 0.5))
doc.saveIncr()
print("stamped", n)
