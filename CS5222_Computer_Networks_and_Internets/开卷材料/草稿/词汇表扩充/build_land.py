# -*- coding: utf-8 -*-
import re, json, importlib.util, os, html

BASE = os.path.dirname(os.path.abspath(__file__))
ENTRIES = []
for i in (1,2,3,4,5):
    spec = importlib.util.spec_from_file_location("p%d" % i, os.path.join(BASE, "part%d.py" % i))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ENTRIES += m.ENTRIES

def key_of(w):
    return re.sub(r"^[^a-z0-9#]+", "", w.lower().replace("\u2019", "'"))

seen, rows = set(), []
for e in ENTRIES:
    w, pos, cn, note, tag = e[:5]
    k = key_of(w)
    if k in seen or not cn: continue
    seen.add(k)
    rows.append(dict(w=w, pos=pos, cn=cn, note=note, tag=tag, k=k))
rows.sort(key=lambda r: (r["k"], r["w"]))
TOTAL = len(rows)
REFS = json.load(open(os.path.join(BASE, "refs.json"))) if os.path.exists(os.path.join(BASE, "refs.json")) else {}

groups = {}
for r in rows:
    g = r["k"][0].upper() if r["k"][0].isalpha() else "#"
    groups.setdefault(g, []).append(r)
order = ["#"] + [chr(ord("A")+i) for i in range(26)]
groups = {g: groups[g] for g in order if g in groups}

PAGES = json.load(open(os.path.join(BASE, "pages_land.json"))) if os.path.exists(os.path.join(BASE, "pages_land.json")) else {}
def esc(s): return html.escape(s, quote=False)

chunks = []
for g, items in groups.items():
    label = g if g != "#" else "0–9"
    chunks.append('<div class="lt"><b>%s</b><span>%d · %s 起</span><i class="mk">##%s##</i></div>'
                  % (label, len(items), esc(items[0]["w"]), g))
    for r in items:
        note = ('<span class="note">%s</span>' % esc(r["note"])) if r["note"] else ""
        ref = REFS.get(r["k"], {})
        z, t = ref.get("z"), ref.get("t")
        rf = ""
        if z or t:
            rf = '<span class="rf">%s｜%s</span>' % ("知%d" % z if z else "知—", "题%d" % t if t else "题—")
        chunks.append('<div class="e"><span class="w">%s</span> <span class="pos">%s</span> <span class="cn">%s</span>%s%s</div>'
                      % (esc(r["w"]), esc(r["pos"]), esc(r["cn"]), (" " + note) if note else "", rf))

idx = "".join('<a class="ic" href="#L%s"><b>%s</b><span class="pg">%s</span><span class="fw">%s</span></a>'
              % (g, g if g != "#" else "0", PAGES.get(g, "··"), esc(groups[g][0]["w"])) for g in groups)

CSS = """
@page { size: A4 landscape; margin: 10mm 8mm 11mm 8mm; }
* { box-sizing: border-box; }
body { font-family: "Times New Roman","Songti SC",serif; font-size: 8pt; line-height: 1.3; color: #000; margin: 0; }
h1 { font-family: "Heiti SC"; font-size: 24pt; margin: 0 0 1mm; letter-spacing: .5pt; }
.sub { font-family: "Heiti SC"; font-size: 8.4pt; margin: 0 0 2.5mm; }
.rule { border-top: 2pt solid #000; margin: 0 0 2.4mm; }
.lead { font-family: "Songti SC"; font-size: 8pt; margin: 0 0 2mm; }
.three { display: flex; gap: 7mm; margin: 0 0 1mm; }
.three > div { flex: 1; }
h2 { font-family: "Heiti SC"; font-size: 9.6pt; margin: 1.8mm 0 1mm; padding: .7mm 0 .5mm; border-top: 1pt solid #000; border-bottom: .4pt solid #000; }
ol, ul { margin: 0 0 1mm 4.5mm; padding: 0; }
li { margin: 0 0 .6mm; }
table.mini { border-collapse: collapse; width: 100%; font-size: 7.4pt; }
table.mini td { border-bottom: .4pt dotted #777; padding: .45mm 1mm .45mm 0; vertical-align: top; }
table.mini td.k { width: 26mm; font-weight: 700; }
.idx { display: grid; grid-template-columns: repeat(13, 1fr); gap: .9mm 1.6mm; margin: .8mm 0 1.4mm; }
.ic { display: block; border: .5pt solid #000; padding: .6mm .8mm; text-decoration: none; color: #000; font-size: 6.6pt; }
.ic b { font-size: 10pt; display: inline-block; min-width: 4.4mm; }
.ic .pg { float: right; font-weight: 700; }
.ic .fw { display: block; font-size: 5.9pt; color: #222; white-space: nowrap; overflow: hidden; }
.cols { column-count: 4; column-gap: 4.6mm; column-rule: .45pt solid #000; }
.lt { break-after: avoid; break-inside: avoid; margin: 1.2mm 0 .8mm; padding-top: .4mm; border-top: 1.2pt solid #000; display: flex; align-items: baseline; gap: 1.4mm; }
.lt b { font-family: "Times New Roman"; font-size: 13.5pt; line-height: .95; }
.lt span { font-size: 6pt; }
.mk { color: #fff; font-size: 4.5pt; font-style: normal; }
.e { break-inside: avoid; margin: 0 0 .5mm; padding-left: 2.2mm; text-indent: -2.2mm; line-height: 1.22; }
.w { font-weight: 700; }
.pos { font-style: italic; font-size: 6.6pt; }
.note { font-size: 7pt; color: #111; }
.note:before { content: "— "; color: #555; }
.rf { font-family: "Heiti SC"; font-size: 6.2pt; color: #000; background: #eee; padding: 0 .6mm; margin-left: .6mm; white-space: nowrap; }
h2.ap { margin-top: 2mm; }
.apgrid { column-count: 2; column-gap: 8mm; }
.aprow { break-inside: avoid; font-size: 7.6pt; margin: 0 0 .8mm; padding-left: 2.6mm; text-indent: -2.6mm; }
.aprow .en { font-family: "Times New Roman"; }
.aprow .zh { font-family: "Songti SC"; color: #111; }
.aprow .zh:before { content: " ＝ "; }
.src { font-family: "Songti SC"; font-size: 6.6pt; color: #222; margin: 1.4mm 0 0; border-top: .4pt solid #000; padding-top: .7mm; }
"""

cover = """
<h1>CS5222 考场词汇表 A–Z · 横版</h1>
<div class="sub">Computer Networks &amp; Internets · %d 条 · 题干词 + 术语 + 缩写 · 每条带「知识册｜习题册」页码 · 2026-12-11 版</div>
<div class="rule"></div>
<div class="three">
<div>
<h2>怎么用（考场上 30 秒）</h2>
<ol>
<li>先用下面字母索引定位页，再按 A–Z 扫词。</li>
<li>词条末尾灰底是页码：<b>知5</b>＝知识点汇编第 5 页（节号 A6）；<b>题12</b>＝习题汇编正文第 12 页。</li>
<li>「—」＝该册没有直接对应条目，别在那儿找。</li>
<li>加粗＝题干最常出现；缩写先展开全称再理解。</li>
<li>本表不管公式：delay、CRC、Dijkstra 的算法仍回知识册对应节。</li>
</ol>
</div>
<div>
<h2>题面最常卡人的 12 个词</h2>
<table class="mini">
<tr><td class="k">appropriate</td><td>合适的（不是“恰当的表扬”）</td></tr>
<tr><td class="k">respectively</td><td>分别地，顺序一一对应</td></tr>
<tr><td class="k">account for</td><td>解释原因；占…比例</td></tr>
<tr><td class="k">given / assume</td><td>已知／假设，后接条件必须用</td></tr>
<tr><td class="k">determine</td><td>求出（通常要算数值）</td></tr>
<tr><td class="k">justify</td><td>给理由，不能只写结论</td></tr>
<tr><td class="k">illustrate</td><td>举例或画图说明</td></tr>
<tr><td class="k">approximately</td><td>近似，允许取整</td></tr>
<tr><td class="k">negligible</td><td>可忽略，直接划掉</td></tr>
<tr><td class="k">trade-off</td><td>权衡：一边好一边坏</td></tr>
<tr><td class="k">i.e. / e.g.</td><td>即（解释）／例如（举例）</td></tr>
<tr><td class="k">zoom in</td><td>放大看图，不是“拉近镜头”</td></tr>
</table>
</div>
<div>
<h2>知识册小节 → 页码</h2>
<table class="mini">
<tr><td class="k">A1 时延/分层</td><td>p1</td><td class="k">A7 控制面/路由</td><td>p6</td></tr>
<tr><td class="k">A2 应用层</td><td>p2</td><td class="k">A8 差错检测</td><td>p7</td></tr>
<tr><td class="k">A3 可靠传输</td><td>p3</td><td class="k">A9 多址接入</td><td>p7</td></tr>
<tr><td class="k">A4 TCP/拥塞</td><td>p4</td><td class="k">A10 局域网</td><td>p8</td></tr>
<tr><td class="k">A5 数据面</td><td>p4</td><td class="k">A11 无线/移动</td><td>p9</td></tr>
<tr><td class="k">A6 地址/DHCP/NAT</td><td>p5</td><td class="k">A12 端到端综合</td><td>p9</td></tr>
</table>
<p class="lead" style="margin-top:1.2mm">习题册：75 张卡，正文 p1–p20；电子版 PDF 页序＝正文页＋1（首页目录）。题号对应见该书首页目录。</p>
</div>
</div>
<h2>字母索引 · 页码</h2>
<div class="idx">%s</div>
<div class="three">
<div>
<h2>单位与记号（算错常因这里）</h2>
<table class="mini">
<tr><td class="k">bit / Byte</td><td>1 Byte = 8 bits；b 比特，B 字节</td></tr>
<tr><td class="k">K / M / G</td><td>链路速率按 1000：1 Mbps = 10⁶ bps</td></tr>
<tr><td class="k">Ki / Mi</td><td>内存按 1024；题面会写清用哪种</td></tr>
<tr><td class="k">ms / µs</td><td>毫秒 10⁻³ s；微秒 10⁻⁶ s</td></tr>
<tr><td class="k">RTT</td><td>一来一回；握手算 1 个 RTT</td></tr>
<tr><td class="k">MSS</td><td>TCP 一段的数据量，不含首部</td></tr>
</table>
</div>
<div>
<h2>词根词缀速拆</h2>
<table class="mini">
<tr><td class="k">re- / de-</td><td>再 / 去除（retransmit、decrease）</td></tr>
<tr><td class="k">inter- / intra-</td><td>之间 / 内部（inter-AS、intra-AS）</td></tr>
<tr><td class="k">trans- / sub-</td><td>跨越 / 子（transmit、subnet）</td></tr>
<tr><td class="k">multi- / semi-</td><td>多 / 半（multiplex、half duplex）</td></tr>
<tr><td class="k">-tion / -ment</td><td>名词：动作或结果（transmission）</td></tr>
<tr><td class="k">-able / -less</td><td>可…的 / 无（reliable、connectionless）</td></tr>
</table>
</div>
<div>
<h2>10 组最容易看错的词</h2>
<table class="mini">
<tr><td class="k">affect / effect</td><td>动词影响 / 名词效果</td><td class="k">adapt / adopt</td><td>适应 / 采用</td></tr>
<tr><td class="k">assume / ensure</td><td>假设 / 确保</td><td class="k">then / than</td><td>然后 / 比</td></tr>
<tr><td class="k">lose / loose</td><td>丢失 / 松的</td><td class="k">discrete / discreet</td><td>离散 / 谨慎</td></tr>
<tr><td class="k">precede / proceed</td><td>在前 / 继续</td><td class="k">principal / principle</td><td>主要的 / 原理</td></tr>
<tr><td class="k">complement / compliment</td><td>补码 / 称赞</td><td class="k">stationary / stationery</td><td>静止 / 文具</td></tr>
</table>
</div>
</div>
<p class="src">来源：Lecture 1–7（601 页课件）、2021/22 期末卷题面、2025Fall 回忆版、Tutorial 1–12、Q&amp;A。页码由关键词命中自动生成，只保证“这页讲到这个词”，不保证是唯一定义页；释义为自用中文，不含教材原文。</p>
<div style="break-before: page;"></div>
""" % (TOTAL, idx)


APPX = """
<h2 class="ap">附录 · 题面句型 20 条（照着读就能懂）</h2>
<div class="apgrid">%s</div>
<p class="src">读法：先找问句的疑问词（which/what/how many/why），再找动词（give/state/explain/compute），最后看括号里的限制（in the worst case、by filling in、briefly）。</p>
""" % "".join(
  '<div class="aprow"><span class="en">%s</span><span class="zh">%s</span></div>' % (a, b)
  for a, b in [
    ("Which is the faster way …? Please explain.", "哪种方式更快？请解释。"),
    ("Show your steps.", "写出步骤（只写答案会扣分）。"),
    ("Will queuing delay occur at Router A?", "路由器 A 会发生排队时延吗？"),
    ("Fill in the table below. (Copy the table to your answer sheet.)", "填下表，并把表抄到答题本。"),
    ("For each of the four interfaces, give the associated range …", "对四个接口分别给出对应地址范围。"),
    ("State one undesirable effect that it will bring to the system.", "说出一个它会带来的不良后果。"),
    ("What are the values of x, y, and z?", "x、y、z 分别是多少？"),
    ("Do you expect the efficiency to be higher or lower? Why?", "你认为效率更高还是更低？为什么？"),
    ("Briefly explain how it works.", "简要说明其工作原理。"),
    ("Draw the resulting shortest-path tree.", "画出得到的最短路径树。"),
    ("With the indicated link costs, compute the shortest path …", "按图中链路代价计算最短路。"),
    ("Assume that … (in the worst case, …)", "假设…（最坏情况下…）。"),
    ("Suppose four active nodes are competing for access …", "设四个活跃节点争用信道…"),
    ("How many RTTs are required to download the webpage?", "下载该网页需要多少个 RTT？"),
    ("What is the minimum distribution time?", "最小分发时间是多少？"),
    ("Name the protocol that …", "说出完成…的协议名。"),
    ("Justify your answer.", "为你的答案给出理由。"),
    ("Compare the two schemes.", "比较两种方案（相同点+不同点）。"),
    ("Note: 1G = 1,000,000,000, 1M = 1,000,000.", "注意单位换算。"),
    ("Which station(s) can cause the hidden terminal problem?", "哪些站会造成隐藏终端问题？"),
  ])

doc = """<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>
%s
<div class="cols">%s</div>
%s
</body></html>""" % (CSS, cover, "".join(chunks), APPX)
open(os.path.join(BASE, "vocab_land.html"), "w").write(doc)
print("landscape html", TOTAL)
