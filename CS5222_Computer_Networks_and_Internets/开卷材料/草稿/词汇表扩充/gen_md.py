# -*- coding: utf-8 -*-
import re, os, json, importlib.util

BASE = os.path.dirname(os.path.abspath(__file__))
ENTRIES = []
for i in (1,2,3,4,5):
    spec = importlib.util.spec_from_file_location("p%d" % i, os.path.join(BASE, "part%d.py" % i))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ENTRIES += m.ENTRIES
REFS = json.load(open(os.path.join(BASE, "refs.json"))) if os.path.exists(os.path.join(BASE, "refs.json")) else {}

def key_of(w): return re.sub(r"^[^a-z0-9#]+", "", w.lower())
seen, rows = set(), []
for e in ENTRIES:
    w, pos, cn, note, tag = e[:5]
    k = key_of(w)
    if k in seen or not cn: continue
    seen.add(k)
    rows.append((k, w, pos, cn, note, tag))
rows.sort()

groups = {}
for k, w, pos, cn, note, tag in rows:
    g = k[0].upper() if k[0].isalpha() else "#"
    groups.setdefault(g, []).append((k, w, pos, cn, note, tag))
order = ["#"] + [chr(ord("A")+i) for i in range(26)]
groups = {g: groups[g] for g in order if g in groups}

out = []
out.append("# CS5222 考场词汇表 A–Z（横版扩充，%d 条）\n" % len(rows))
out.append("更新：2026-12-11。用途：开卷考试读题时按首字母查词；打印版见 [CS5222_词汇表_A-Z_扩充版.pdf](../开卷材料/CS5222_词汇表_A-Z_扩充版.pdf)（A4 横版 8 页）。\n")
out.append("排序方式：严格按字母序（缩写按字母读音顺序插入），不是按章节。技术定义与公式仍回 [知识点汇编](../开卷材料/CS5222_知识点汇编.pdf)。\n")
out.append("末列「知｜题」＝知识点汇编页码｜习题汇编正文页码；「—」表示该册没有直接对应条目；页码由关键词命中生成，只保证该页讲到这个词。\n")
out.append("## 字母索引\n")
out.append("| " + " | ".join(g if g != "#" else "0–9" for g in groups) + " |")
out.append("|" + "---|" * len(groups))
out.append("| " + " | ".join(str(len(v)) for v in groups.values()) + " |\n")
for g, items in groups.items():
    out.append("## %s\n" % (g if g != "#" else "0–9"))
    out.append("| 词 | 词性 | 释义与考场提示 | 知｜题 |")
    out.append("| --- | --- | --- | --- |")
    for k, w, pos, cn, note, tag in items:
        nn = note.replace("|", "/")
        rf = REFS.get(k, {})
        z, t = rf.get("z"), rf.get("t")
        rs = "%s｜%s" % ("知%d" % z if z else "—", "题%d" % t if t else "—")
        if not z and not t: rs = "—"
        out.append("| **%s** | %s | %s%s | %s |" % (w, pos, cn, ("；" + nn) if nn else "", rs))
    out.append("")

open(os.path.join(BASE, "vocab_land.md"), "w").write("\n".join(out))
print("md", len(out), "entries", len(rows))
