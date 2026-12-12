
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "card.html").read_text()
data = json.loads((HERE / "blocks.json").read_text())
B = {}
for pg in data:
    for b in pg["blocks"]:
        B[b["id"]] = b["html"]

def retitle(html, old, new):
    return html.replace(old, new, 1)

p0b = retitle(B["p1-b4"], "§0.4 答不出来时先接一句", "§P0b 答不出来时先接一句（概念题也能用）")

c9 = retitle(B["p1-b14"], "§C9 Dijkstra / DV 填表", "§G1 填表与手算（Dijkstra / DV / 转发表）")
g1_body = re.sub(r"^<h2>.*?</h2>\s*", "", B["p3-b0"], count=1, flags=re.S)
g1_body = g1_body.replace('<p><span class="lab">坑</span>漏一轮；p(v) 不跟着改；并列不写 tie。</p>', '')
merged_g1 = c9 + "\n" + g1_body

g3 = B["p3-b2"].replace('<p class="en">For 1 to 4, station 3 is hidden. For 1 to 5, there is no hidden terminal in the given topology.</p>', '')

idx = B["p3-b14"].replace("<td>C9 · G1</td>", "<td>G1</td>")
e6 = B["p3-b10"].replace("<th>正确拼写</th><th>正确拼写</th>", "<th>术语</th><th>术语</th>")
t01 = B["p1-b1"].replace('<table class="tight"><tr><th>分</th>', '<table class="tight w"><tr><th>分</th>')
units = '<p><b>§0.4 单位补</b>　μs = 10⁻⁶ s；光纤传播 ≈ 2×10⁸ m/s；题目给 B 时先 ×8 再算。</p>'

pages = [
    {"h1": data[0]["h1"], "meta": data[0]["meta"], "cls": "",
     "cols": [["p1-b0", t01, "p1-b2", "p1-b3", units],
              ["p1-b5", "p1-b6", "p1-b7", "p1-b8"],
              ["p1-b9", "p1-b10", "p1-b11", "p1-b12", "p1-b13"]]},
    {"h1": data[1]["h1"], "meta": data[1]["meta"], "cls": "",
     "cols": [["p2-b0", "p1-b4", "p2-b1", "p2-b2", "p2-b3"],
              ["p2-b4", "p2-b5", "p2-b6", "p2-b7", "p2-b8"],
              ["p2-b9", "p2-b10"]]},
    {"h1": data[2]["h1"], "meta": data[2]["meta"], "cls": "",
     "cols": [["__G1__", "p3-b1", g3, "p3-b3", "p3-b4", "p3-b5"],
              ["p3-b6", "p3-b7", "p3-b8", "p3-b9", e6],
              ["p3-b11", "p3-b12", "p3-b13", idx]]},
]

p4 = (HERE / "page4.html").read_text()
p4_inner = p4.split('<div class="cols">')[1].rsplit('<div class="foot">', 1)[0].rsplit("</div>", 1)[0]
p4_blocks = [x.strip() for x in re.split(r"(?=<h2>)", p4_inner) if x.strip()]
pages.append({"h1": re.search(r"<h1>.*?</h1>", p4).group(0),
              "meta": re.search(r'<p class="meta">.*?</p>', p4).group(0), "cls": " big",
              "cols": [[p4_blocks[0], p4_blocks[3]], [p4_blocks[1], p4_blocks[2], p4_blocks[4]], [p4_blocks[6], p4_blocks[5]]]})


css = '<!doctype html><html><head><meta charset="utf-8"><style>' + (HERE / "style.css").read_text() + "</style>"
extra = """
.cols{display:flex;align-items:flex-start}
.col{box-sizing:border-box;width:94.33mm;padding:0 1.86mm;border-left:.4pt solid #000}
.col:first-child{border-left:none;padding-left:0}
.col:last-child{padding-right:0}
table.w td:nth-child(1),table.w th:nth-child(1){width:12%}
table.w td:nth-child(2),table.w th:nth-child(2){width:15%}
.page.big{font-size:9.55pt;line-height:1.46}
.page.big .en{font-size:9.0pt}
.page.big h2{font-size:9.6pt;margin:3mm 0 1.2mm}
.page.big .lst p{font-size:8.65pt;line-height:1.4;margin:0 0 .9mm}
.page.big .lst b{font-size:7.6pt}
.page.big .lab{font-size:7.2pt}
.page.big p{margin:0 0 1mm}
.toc h2{margin:0 0 2mm}
.toc-row{display:flex;align-items:baseline;justify-content:space-between;gap:2mm;font-size:8.5pt;line-height:1.25;padding:0 0 .8mm;margin:0 0 .8mm;border-bottom:.3pt dotted #555}
.toc-row .p{font-family:"Times New Roman",serif;font-size:8.6pt}
.toc-group{margin:0 0 2.4mm}
.toc2 .col{width:50%}
.toc2 .col + .col{padding-left:6mm}
"""
css = css.replace("</style>", extra + "</style>")

labels = ["总则与计算题", "概念题：定义、原因、判断、对比、流程", "图表题、卷面操作与拼写", "高频对比、判断陷阱与考场流程"]
page_htmls = []
for pg in pages:
    cols_html = []
    for col in pg["cols"]:
        buf = []
        for bid in col:
            if bid == "__G1__": buf.append(merged_g1)
            elif bid.startswith("<"): buf.append(bid)
            else: buf.append(B.get(bid, bid))
        cols_html.append("\n".join(buf))
    page_htmls.append({"h1": pg["h1"], "meta": pg["meta"], "cls": pg["cls"], "cols": cols_html})

total = len(pages) + 1
toc_cols = [[0, 1], [2, 3]]
toc_parts = []
for group in toc_cols:
    parts = []
    for pi in group:
        hs = [re.sub(r"<.*?>", "", h).strip() for h in re.findall(r"<h2>(.*?)</h2>", "\n".join(page_htmls[pi]["cols"]), re.S)]
        rows = "\n".join('<div class="toc-row"><span>%s</span><span class="p">%d</span></div>' % (h, pi + 2) for h in hs)
        parts.append('<div class="toc-group"><h2>第 %d 页 · %s</h2>\n%s</div>' % (pi + 2, labels[pi], rows))
    toc_parts.append("\n".join(parts))

toc_page = """<div class="page toc">
<h1>CS5222 英文作答句型卡 · 目录</h1>
<p class="meta">共 %d 页：第 1 页目录，第 2–5 页正文。按题型查，不按章节；右边数字是正文页码，每页页脚也有「n / %d」。</p>
<div class="cols toc2">
<div class="col">%s</div>
<div class="col">%s</div>
</div>
<div class="foot"><span>CS5222 · 英文作答句型卡（黑白·横版）</span><span>1 / %d</span></div>
</div>""" % (total, total, toc_parts[0], toc_parts[1], total)

out = [css + "<body>", toc_page]
for pi, pg in enumerate(page_htmls, 2):
    out.append('<div class="page%s">' % pg["cls"])
    out.append(pg["h1"])
    out.append(pg["meta"])
    out.append('<div class="cols">')
    for col in pg["cols"]:
        out.append('<div class="col">')
        out.append(col)
        out.append("</div>")
    out.append("</div>")
    out.append('<div class="foot"><span>CS5222 · 英文作答句型卡（黑白·横版）</span><span>%d / %d</span></div>' % (pi, total))
    out.append("</div>")
out.append("</body></html>")
(HERE / "card.html").write_text("\n".join(out))
print("built", total, "pages")