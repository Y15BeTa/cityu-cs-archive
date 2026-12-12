import pathlib, re
src_path = pathlib.Path("/Users/user/Documents/CS5222/开卷材料/草稿/past_papers_bilingual.html")
src = src_path.read_text()
out_dir = pathlib.Path("/Users/user/Documents/CS5222/学习笔记/开卷材料源稿/往年卷精解")
heads = [(m.group(1), re.sub(r"<.*?>", "", m.group(2))) for m in re.finditer(r"<h([23])>(.*?)</h\1>", src, re.S)]

def where(txt):
    k = txt[:3].strip() if txt[:1] in "AB" else txt[:1]
    return "第 2 页" if k.startswith("A") else "第 3 页"

def rows(items):
    return "\n".join('<div class="trow"><span>%s</span><span class="p">%s</span></div>' % (x, where(x)) for t, x in items)

A = [(t, x) for t, x in heads if x.startswith("A") and x[1:2].isdigit()]
B = [(t, x) for t, x in heads if x.startswith("B") and x[1:2].isdigit()]
C = [(t, x) for t, x in heads if x.startswith("C ")]

toc = """<div class="tocpage">
<h1>CS5222 往年期末卷 · 中英对照精解 · 目录</h1>
<p class="meta">共 3 页：第 1 页目录，第 2–3 页正文。A 为 2021/22 官方卷 8 题（题面英文摘录＋中文翻译＋解答＋可抄的英文句），B 为 2025Fall 回忆版 11 题（非官方），C 为公式与单位速查。</p>
<div class="toctwo">
<div class="toccol">
<div class="tocsec">A 2021/22 官方卷（8 题 / 100 分）</div>
%s
<p class="tocnote">用法：A 部分当限时模拟（8 题、2 小时）。每题先读 EN 与「中」，再遮住「解 / 答 / 写」自己做，最后对照「写」行记句型。</p>
</div>
<div class="toccol">
<div class="tocsec">B 2025Fall 回忆版（11 题，非官方）</div>
%s
<div class="tocsec">C 公式与单位</div>
%s
<p class="tocnote">B 部分对标本届可能的变化：改数值、去数值求通用公式、跨题组合。C 考前 3 分钟过一遍。</p>
</div>
</div>
<div class="topicmap">
<div class="tocsec">按主题查（题号 → 页）</div>
<div class="topic3">
<div class="topicrow">时延 / 吞吐　A1 · B1 · B3</div>
<div class="topicrow">协议识别　A2 · B2</div>
<div class="topicrow">P2P / 分发　A3</div>
<div class="topicrow">HTTP / RTT　B4</div>
<div class="topicrow">TCP 序号 / 拥塞　A4 · B7</div>
<div class="topicrow">转发 / 最长前缀　A5</div>
<div class="topicrow">子网 / 地址块　B8</div>
<div class="topicrow">路由 / Dijkstra　A6 · B9</div>
<div class="topicrow">ALOHA　A7 · B10</div>
<div class="topicrow">无线 / 隐藏终端　A8</div>
<div class="topicrow">校验和 / CRC　B5 · B11</div>
<div class="topicrow">分片　B6</div>
</div>
<p class="tocnote">先按主题定位题号，再按题号翻到对应页；每题末尾的「写」行可直接抄进答题本。</p>
</div>
</div>""" % (rows(A), rows(B), rows(C))

css_add = """
.tocpage{break-after:page;page-break-after:always}
.toctwo{display:flex;gap:9mm}
.toccol{width:50%;box-sizing:border-box}
.toccol + .toccol{border-left:.5pt solid #000;padding-left:9mm}
.tocsec{font-family:"Heiti SC";font-size:9.2pt;margin:3.4mm 0 1.6mm;padding:1mm 0 .6mm;border-top:1.2pt solid #000;border-bottom:.4pt solid #000;break-after:avoid}
.tocsec:first-child{margin-top:0}
.trow{display:flex;justify-content:space-between;gap:3mm;font-size:8.4pt;line-height:1.2;padding:0 0 .9mm;margin:0 0 .9mm;border-bottom:.3pt dotted #000}
.trow .p{white-space:nowrap;font-family:"Heiti SC";font-size:7.5pt}
.tocnote{font-size:7.4pt;line-height:1.32;margin:3mm 0 2mm;padding:1.2mm 0 0;border-top:.5pt solid #000}
.topicmap{margin:6mm 0 0;padding-top:1mm;border-top:1pt solid #000}
.topic3{column-count:3;column-gap:8mm}
.topicrow{font-size:8.2pt;line-height:1.25;padding:0 0 .9mm;margin:0 0 .9mm;border-bottom:.3pt dotted #000}
"""
src2 = src.replace("</style>", css_add + "</style>", 1)
src2 = src2.replace("<body>", "<body>" + toc, 1)
(out_dir / "past_papers_bilingual.html").write_text(src2)
print("ok", len(src2))