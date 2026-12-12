
import pymupdf, json, re, sys
p = sys.argv[1]
d = pymupdf.open(p)
keys = ["cha1","cha2","cha3","cha4","cha5","cha6","cha7","qa1","qa2","qa3","qa45","dij","idx"]
order = []
for i in range(d.page_count):
    t = d[i].get_text("text")[:120]
    if "第 1 章" in t and "cha1" not in order: order.append("cha1")
    elif "第 2 章" in t and "cha2" not in order: order.append("cha2")
    elif "第 3 章" in t and "cha3" not in order: order.append("cha3")
    elif "第 4 章" in t and "cha4" not in order: order.append("cha4")
    elif "第 5 章" in t and "cha5" not in order: order.append("cha5")
    elif "第 6 章" in t and "cha6" not in order: order.append("cha6")
    elif "第 7 章" in t and "cha7" not in order: order.append("cha7")
    elif "随堂 Q&A" in t:
        for k in ("qa1","qa2","qa3","qa45"):
            if k not in order:
                order.append(k); break
    elif "算法专题" in t and "dij" not in order: order.append("dij")
    elif "索引" in t and "idx" not in order: order.append("idx")
# page numbers: first page of each key, skipping the cover
pages = {}
seen = set()
for i in range(1, d.page_count):
    t = d[i].get_text("text")[:120]
    for m, k in [(r"第 1 章","cha1"),(r"第 2 章","cha2"),(r"第 3 章","cha3"),(r"第 4 章","cha4"),
                 (r"第 5 章","cha5"),(r"第 6 章","cha6"),(r"第 7 章","cha7")]:
        if m in t and k not in seen:
            pages[k] = i+1; seen.add(k)
    if "随堂 Q&A" in t:
        for k in ("qa1","qa2","qa3","qa45"):
            if k not in seen:
                pages[k] = i+1; seen.add(k); break
    if "算法专题" in t and "dij" not in seen:
        pages["dij"] = i+1; seen.add("dij")
    if "索引" in t and "idx" not in seen:
        pages["idx"] = i+1; seen.add("idx")
out = {"total": d.page_count, "start": pages}
print(json.dumps(out, ensure_ascii=False))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
