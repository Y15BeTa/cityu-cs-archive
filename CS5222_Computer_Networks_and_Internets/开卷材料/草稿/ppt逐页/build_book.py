
import json, os, re, html

W = "/Users/user/Documents/CS5222/开卷材料/草稿/ppt逐页"
ORDER = [
    ("cha1", "第 1 章", "Introduction 导论"),
    ("cha2", "第 2 章", "Application Layer 应用层"),
    ("cha3", "第 3 章", "Transport Layer 传输层"),
    ("cha4", "第 4 章", "Network Layer: Data Plane 数据平面"),
    ("cha5", "第 5 章", "Network Layer: Control Plane 控制平面"),
    ("cha6", "第 6 章", "Link Layer 链路层"),
    ("cha7", "第 7 章", "Wireless & Mobile 无线与移动"),
    ("qa1", "随堂 Q&A", "第 1 章选择题"),
    ("qa2", "随堂 Q&A", "第 2 章选择题"),
    ("qa3", "随堂 Q&A", "第 3 章选择题"),
    ("qa45", "随堂 Q&A", "第 4、5 章选择题"),
    ("dij", "算法专题", "Dijkstra 手算过程"),
]
DROP = re.compile(r"^(introduction|network layer|transport layer|application layer|link layer|wireless|security|chapter \d+.*|cs \d+.*|\d+-\d+|\d+)$", re.I)

def clean(t):
    lines = []
    for ln in t.split("\n"):
        s = ln.strip()
        if not s or DROP.match(s):
            continue
        lines.append(s)
    return lines

TERMS = ["dtrans","dprop","queueing","throughput","circuit switching","packet switching","DSL","TDM","FDM",
         "layering","encapsulation","HTTP","cookies","DNS","SMTP","socket","UDP","TCP","rdt","GBN","SR","checksum",
         "CRC","slow start","congestion control","AIMD","Reno","flow control","datagram","fragmentation","NAT","DHCP",
         "CIDR","longest prefix","Dijkstra","distance vector","OSPF","BGP","ICMP","IPv6","ARP","Ethernet","CSMA",
         "ALOHA","VLAN","MPLS","802.11","mobility","RSA","TLS","firewall"]

def build_index():
    rows = []
    for term in TERMS:
        hits = []
        for key, chap, title in ORDER:
            tpath = os.path.join(W, "notes", key + "_text.json")
            if not os.path.exists(tpath):
                continue
            texts = json.load(open(tpath))
            pages = [t["n"] for t in texts if term.lower() in t["text"].lower()]
            if pages:
                short = chap.replace("第 ", "").replace(" 章", "")
                hits.append(short + ":" + ",".join(str(p) for p in pages[:8]))
        if hits:
            rows.append((term, "  ".join(hits)))
    return rows

def build():
    parts = []
    toc = []
    for key, chap, title in ORDER:
        npath = os.path.join(W, "notes", key + "_notes.json")
        if not os.path.exists(npath):
            print("skip (no notes):", key)
            continue
        notes = json.load(open(npath))
        texts = json.load(open(os.path.join(W, "notes", key + "_text.json")))
        notes = {n["n"]: n for n in notes}
        texts = {t["n"]: t for t in texts}
        n_max = max(texts)
        toc.append((key, chap, title, n_max))
        parts.append(f'<section class="ch"><div class="chhead"><span class="chk">{chap}</span> {html.escape(title)}'
                     f'<span class="chr">PPT 1–{n_max}</span></div><div class="cols">')
        for i in range(1, n_max + 1):
            nt = notes.get(i, {"zh": "", "exam": ""})
            tx = texts.get(i, {"text": "", "visual": False})
            lines = clean(tx["text"])
            head = lines[0] if lines else ""
            if len(head) > 46:
                head = head[:44] + "…"
            vis = bool(tx.get("visual")) and os.path.exists(os.path.join(W, "slides", key, f"s{i:03d}.png"))
            cls = "e vis" if vis else "e txt"
            body = [f'<div class="e {("vis" if vis else "txt")}">',
                    f'<div class="h"><span class="n">{i}</span><span class="t">{html.escape(head)}</span></div>']
            if vis:
                body.append(f'<img src="slides/{key}/s{i:03d}.png">')
            else:
                rest = " · ".join(lines[1:]) if len(lines) > 1 else " · ".join(lines)
                rest = rest[:260] + ("…" if len(rest) > 260 else "")
                if rest:
                    body.append(f'<p class="src">{html.escape(rest)}</p>')
            if nt["zh"]:
                body.append(f'<p class="zh">{html.escape(nt["zh"])}</p>')
            if nt.get("exam"):
                body.append(f'<p class="ex"><b>考</b>{html.escape(nt["exam"])}</p>')
            body.append("</div>")
            parts.append("".join(body))
        parts.append("</div></section>")
    pages = {}
    total = ""
    pj = os.path.join(W, "pages.json")
    if os.path.exists(pj):
        pd = json.load(open(pj))
        pages = pd.get("start", {})
        total = pd.get("total", "")

    EXAM_ROWS = [
        ("四种时延与总延迟", ["dtrans", "dprop", "queueing"]),
        ("吞吐量与瓶颈链路", ["throughput"]),
        ("分组交换 vs 电路交换", ["circuit switching", "packet switching"]),
        ("分层、封装与各层单元", ["encapsulation", "layering"]),
        ("HTTP 时延（持久/非持久）", ["HTTP"]),
        ("邮件协议链 SMTP/POP/IMAP", ["SMTP"]),
        ("DNS 查询与资源记录", ["DNS"]),
        ("socket 与 UDP/TCP 服务", ["socket"]),
        ("TCP 序号、ACK 与握手", ["sequence number", "SYN"]),
        ("checksum 计算", ["checksum"]),
        ("GBN 与 SR 窗口", ["GBN", "SR"]),
        ("慢启动与拥塞控制", ["slow start", "congestion control"]),
        ("IP 分片与 offset", ["fragmentation"]),
        ("子网/CIDR/最长前缀", ["CIDR", "longest prefix"]),
        ("DHCP 与 NAT", ["DHCP", "NAT"]),
        ("Dijkstra / 距离向量", ["Dijkstra", "distance vector"]),
        ("ARP / 以太网 / 交换机", ["ARP", "Ethernet"]),
        ("CSMA / ALOHA / 802.11", ["ALOHA", "CSMA", "802.11"]),
        ("CRC 模二除法", ["CRC"]),
        ("安全：RSA / TLS", ["RSA", "TLS"]),
    ]

    SHORT = {"cha1": "1", "cha2": "2", "cha3": "3", "cha4": "4", "cha5": "5", "cha6": "6", "cha7": "7",
             "qa1": "Q1", "qa2": "Q2", "qa3": "Q3", "qa45": "Q4-5", "dij": "算法", "idx": "索引"}

    def hit(term, text):
        low = text.lower()
        t = term.lower()
        if len(t) <= 5 and " " not in t:
            return re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", low) is not None
        return t in low

    def refs(terms, max_ch=2, max_pg=4):
        out = []
        for term in terms:
            per = []
            for key, chap, title in ORDER:
                tt = os.path.join(W, "notes", key + "_text.json")
                if not os.path.exists(tt):
                    continue
                rows = json.load(open(tt))
                title_hits, other_hits = [], []
                for r in rows:
                    if not hit(term, r["text"]):
                        continue
                    first = next((x for x in r["text"].splitlines() if x.strip()), "")
                    (title_hits if hit(term, first) else other_hits).append(r["n"])
                if title_hits or other_hits:
                    pick = (title_hits + other_hits)[:max_pg]
                    per.append((SHORT.get(key, chap), pick))
            if per:
                out = per[:max_ch]
                break
        return out

    exam_html = ""
    for name, terms in EXAM_ROWS:
        groups = refs(terms)
        if groups:
            chap_cell = "，".join(html.escape(lab) for lab, _ in groups)
            page_cell = "，".join(html.escape(", ".join(str(p) for p in pgs)) for _, pgs in groups)
        else:
            chap_cell, page_cell = "—", "—"
        exam_html += (
            f'<tr><td class="ek"><b>{html.escape(name)}</b>'
            f'<span class="ew">· {html.escape(" ".join(terms))}</span></td>'
            f'<td class="ec">{chap_cell}</td><td class="er">{page_cell}</td></tr>')

    toc_html = "".join(
        f'<tr><td class="tc">{SHORT.get(key, key)}</td><td>{html.escape(title)}</td><td class="tr">1–{n}</td>'
        f'<td class="tr">p.{html.escape(str(pages.get(key, "–")))}</td></tr>' for key, chap, title, n in toc)
    meta = f"{total} 页 · 双面约 {max(1, round(int(total) / 2))} 张" if total else ""

    cover = f"""
<section class="cover">
<div class="ct">CS5222 Computer Networks &amp; Internets</div>
<div class="cs">PPT 逐页精讲 · 中英对照 · 黑白高对比打印版<span class="cmeta">{meta}</span></div>
<div class="crow">
<div class="cA">
<div class="csec">考试与携带</div>
<div class="cinfo">
<div><b>时间</b><span>12-11（五）18:30–20:30，2 小时</span></div>
<div><b>地点</b><span>LT-5（YEUNG 楼），座位 0141</span></div>
<div><b>可带</b><span>Canvas 资料纸质版（讲义 / Q&amp;A / Tutorial / Assignment 及答案）、自备纸质笔记、批准计算器</span></div>
<div><b>禁带</b><span>教材及教材片段打印件、电脑 / 手机 / iPad</span></div>
<div><b>不考</b><span>Socket programming、Wireshark assignment</span></div>
</div>
<div class="csec">怎么用</div>
<ul class="cbul">
<li><b>按 PPT 页码</b>：章标题右侧写起止页；条目左上黑块数字＝PPT 页码。</li>
<li><b>每条三行</b>：原页摘录/原图 →「讲」→「考」；留空＝无考点。</li>
<li><b>按术语</b>：末页 51 条关键词 →「章:页码」。</li>
</ul>
</div>
<div class="cB">
<div class="csec">本册结构（章 ⟶ PPT ⟶ 本册页）</div>
<table class="ctoc">
<tr><th>章</th><th>内容</th><th>PPT</th><th>本册</th></tr>
{toc_html}
</table>
<div class="csec">和其他几份材料怎么配</div>
<ul class="cbul">
<li><b>本册</b>：按 PPT 页对照，看一页就知道讲什么、怎么考。</li>
<li><b>知识点汇编</b>：定义与公式的成体系正文；<b>习题汇编</b>：75 卡练手。</li>
<li><b>往年卷精解 / 词汇表 / 考场索引</b>：套卷、英文术语、翻页入口。</li>
</ul>
</div>
<div class="cC">
<div class="csec">考场高频考点（关键词 → 章/节 ＋ PPT 页码）</div>
<table class="cexam">
<tr><th>考点与关键词</th><th>章/节</th><th>PPT 页</th></tr>
{exam_html}
</table>
<div class="clg">章/节多个时写成「1，2」，PPT 页按相同次序对应（前段属第一个章/节，后段属第二个）。Q3、Q4-5＝随堂 Q&amp;A。</div>
</div>
</div>
<div class="csec">往年卷面结构（2021/22 Sem A：8 题 100 分，2–4 小问；仅参考，非今年承诺）</div>
<div class="cq">
<div><b>1</b> Delay 14′ <span>算哪种更快；Router A 排队</span></div>
<div><b>2</b> Protocols 10′ <span>ARP/DHCP/TCP/CSMA-CD/SMTP</span></div>
<div><b>3</b> P2P 11′ <span>分发时间；可扩展性；找 peer</span></div>
<div><b>4</b> TCP 15′ <span>RTT 数、吞吐、Seq/ACK</span></div>
<div><b>5</b> Forward 16′ <span>8 位地址最长前缀</span></div>
<div><b>6</b> Dijkstra 14′ <span>填 D,p；画最短路径树</span></div>
<div><b>7</b> ALOHA 8′ <span>效率；pure vs slotted</span></div>
<div><b>8</b> Wireless MAC 12′ <span>hidden terminal；802.11</span></div>
</div>
<div class="csec">最容易踩的 8 个坑</div>
<div class="cpits">
<div>超时只说明「很可能丢」，不等于确定丢失</div>
<div>d_trans=L/R 与 d_prop=d/s 别混，单位 bits/bytes</div>
<div>GBN 单计时器、SR 每包一个计时器</div>
<div>分片 offset 以 8 字节为单位，MF 末片为 0</div>
<div>3 个重复 ACK 走快速恢复；超时 cwnd 才回 1</div>
<div>子网可用主机要减 2（网络＋广播地址）</div>
<div>TDM 每用户速率＝链路速率 ÷ 时隙数</div>
<div>路由器处理到网络层，交换机只到链路层</div>
</div>
<div class="csec">公式与单位速查（可照抄，符号同课件）</div>
<div class="cflist">
<div><b>总时延</b> d_nodal = d_proc + d_queue + d_trans + d_prop</div>
<div><b>传输/传播</b> d_trans = L/R；d_prop = d/s（s ≈ 2×10⁸ m/s）</div>
<div><b>存储转发</b> P 个包经 N 条链路 ≈ (P+N−1)·L/R</div>
<div><b>排队强度</b> La/R：→1 时延急升，&gt;1 队列无限增长</div>
<div><b>吞吐</b> = min(Rs, Rc)；K 条共享 R 时 ≈ min(Rc, Rs, R/K)</div>
<div><b>停等利用率</b> = (L/R) ÷ (L/R + RTT + L/R)</div>
<div><b>窗口</b> GBN ≤ 2^k − 1；SR ≤ 2^(k−1)（k 为序号位数）</div>
<div><b>时隙 ALOHA</b> Np(1−p)^(N−1)，max 1/e ≈ 0.37；纯 1/(2e) ≈ 0.18</div>
<div><b>CSMA/CD 效率</b> = 1 ÷ (1 + 5·d_prop/d_trans)</div>
<div><b>CRC</b> 余数 = (D·2^r) mod G（r=|G|−1）；<b>校验和</b> 反码求和再取反，接收端全 1 为对</div>
<div><b>IP 分片</b> 每片数据 = 8·⌊(MTU−20)/8⌋；offset = 首字节 ÷ 8</div>
<div><b>子网</b> 可用主机 = 2^h − 2；/n 块大小 = 2^(32−n)</div>
<div><b>TCP 序号</b> 按字节；ACK = 期望收到的下一个字节号</div>
<div><b>拥塞窗口</b> 超时 → cwnd=1；3 dup ACK → ssthresh=cwnd/2，cwnd=ssthresh+3</div>
</div>
<div class="csec">考场 120 分钟怎么走</div>
<div class="cflow">
<div><b>① 定位</b> 读题先抓术语（delay / fragmentation / GBN / longest prefix），翻末页索引找章:页码。</div>
<div><b>② 套式</b> 计算题先抄公式区对应行，再代数；单位与 bits/bytes 当场标在卷上。</div>
<div><b>③ 配速</b> 8 题 120 分钟，单题约 15 分钟；卡住先写能得分的两小问再跳。</div>
<div><b>④ 收尾</b> 每问检查 offset 是否 ÷8、掩码是否减 2、ACK 是否 +1。</div>
</div>
<div class="csec">最容易混的五对概念（问的是哪一个，先分清）</div>
<div class="cpair">
<div><b>forwarding</b> 本地查表搬包 ↔ <b>routing</b> 全局算路径</div>
<div><b>流量控制</b> 收发速率匹配 ↔ <b>拥塞控制</b> 网络整体过载</div>
<div><b>d_trans=L/R</b> 看包长与带宽 ↔ <b>d_prop=d/s</b> 看距离与介质</div>
<div><b>GBN</b> 单计时器、丢乱序 ↔ <b>SR</b> 每包计时器、缓存乱序</div>
<div><b>电路交换</b> 先建链再独占 ↔ <b>分组交换</b> 共享、会排队</div>
</div>
</section>
"""
    css = """
@page { size: A4 landscape; margin: 6mm 6mm 9mm 6mm; }
* { box-sizing: border-box; }
body { margin:0; font-family: "Helvetica Neue", Helvetica, Arial, "PingFang SC", "Heiti SC", "Songti SC", sans-serif;
       color:#000; background:#fff; font-size: 6.9pt; line-height: 1.32; }
.cover { break-after: page; padding: 2mm 1mm 0; }
.cover .ct { font-size: 15.5pt; font-weight: 700; }
.cover .cs { font-size: 9pt; margin-top: .9mm; border-bottom: 1.1pt solid #000; padding-bottom: 1.4mm; }
.cover .cmeta { float: right; font-size: 8pt; font-weight: 400; }
.cover .crow { display: flex; gap: 3.4mm; margin-top: 1.8mm; }
.cover .cA { width: 25%; }
.cover .cB { width: 30%; }
.cover .cC { width: 45%; }
.cover .csec { font-size: 7.6pt; font-weight: 700; border-bottom: .8pt solid #000; padding-bottom: .2mm; margin: 1.05mm 0 .6mm; }
.cover ul.cbul { margin: 0; padding-left: 3.1mm; font-size: 6.5pt; line-height: 1.32; }
.cover .cbul li { margin-bottom: .7mm; }
.cover table { border-collapse: collapse; width: 100%; table-layout: fixed; font-size: 6.55pt; }
.cover th { font-size: 6.6pt; border-bottom: .6pt solid #000; text-align: left; padding: .35mm .7mm; }
.cover td { padding: .25mm .6mm; border-bottom: .18pt solid #000; vertical-align: top; line-height: 1.32; }
.cover .cinfo div { display: flex; gap: 1.4mm; border-bottom: .2pt dotted #000; padding: .4mm 0; font-size: 6.7pt; line-height: 1.32; }
.cover .cinfo b { flex: none; width: 7.6mm; }
.cover .cinfo span { flex: 1; }
.cover .ek .ew { margin-left: .9mm; }
.cover .cflow { display: flex; gap: 2mm; }
.cover .cflow div { flex: 1; border-left: 1.6pt solid #000; padding-left: 1.2mm; font-size: 6.3pt; line-height: 1.26; }
.cover .cpair { columns: 2; column-gap: 5mm; font-size: 6.55pt; line-height: 1.3; }
.cover .cpair div { break-inside: avoid; margin-bottom: 1mm; padding-left: 2.6mm; text-indent: -2.6mm; }
.cover .cpair div { text-indent: 0; padding-left: 2.4mm; }
.cover .cpair div::before { content: "▸ "; margin-left: -2.4mm; }
.cover .ctoc td:nth-child(1), .cover .ctoc th:nth-child(1) { width: 7mm; font-weight: 700; }
.cover .ctoc td:nth-child(3), .cover .ctoc th:nth-child(3) { width: 11mm; text-align: right; }
.cover .ctoc td:nth-child(4), .cover .ctoc th:nth-child(4) { width: 10mm; text-align: right; }
.cover .cexam { font-size: 6.3pt; }
.cover .cexam th { padding: .3mm .6mm; }
.cover .cexam td { padding: .25mm .6mm; line-height: 1.26; }
.cover .cexam th:nth-child(2), .cover .cexam td:nth-child(2) { width: 16mm; text-align: left; white-space: nowrap; padding-left: 3.2mm; }
.cover .cexam th:nth-child(3), .cover .cexam td:nth-child(3) { width: 43mm; text-align: left; white-space: nowrap; padding-left: 4.5mm; }
.cover .clg { font-size: 5.9pt; line-height: 1.25; margin-top: .5mm; }
.cover .ek .ew { font-size: 6.05pt; color: #111; }
.cover .cq { display: flex; gap: 1.8mm; }
.cover .cq div { flex: 1; border: .5pt solid #000; padding: .5mm .8mm; font-size: 6.5pt; line-height: 1.28; }
.cover .cq div span { display: block; font-size: 6pt; }
.cover .cpits { columns: 4; column-gap: 3mm; font-size: 6.25pt; line-height: 1.26; }
.cover .cpits div { break-inside: avoid; margin-bottom: .45mm; }
.cover .cpits div::before { content: "▸ "; }
.cover .cflist { columns: 3; column-gap: 3.2mm; font-size: 6.25pt; line-height: 1.27; }
.cover .cflist div { break-inside: avoid; margin-bottom: .5mm; }
.book { }
.cols { column-count: 3; column-gap: 4.5mm; column-rule: .35pt solid #000; column-fill: auto; }
section.ch { break-before: page; }
section.ch:first-of-type { break-before: auto; }
.chhead { column-span: all; font-size: 9.6pt; font-weight: 700; border-top: 1.1pt solid #000; border-bottom: .5pt solid #000;
          padding: 1.2mm 0 1.2mm; margin: 0 0 1.6mm; break-after: avoid; }
.chhead .chk { display:inline-block; border:.8pt solid #000; padding:0 1.4mm; margin-right:2mm; font-size:8.6pt; }
.chhead .chr { float:right; font-weight:400; font-size:7.6pt; }
.e { break-inside: avoid; margin: 0 0 1.5mm; padding-bottom: 1.2mm; border-bottom: .3pt dotted #000; }
.h { font-weight: 700; font-size: 7.2pt; margin-bottom: .5mm; }
.h .n { display:inline-block; background:#000; color:#fff; padding:0 1mm; margin-right:1.2mm; font-size:7pt; }
.e img { width: 100%; max-height: 48mm; object-fit: contain; display:block; border: .4pt solid #000; margin: .6mm 0 .8mm; }
p { margin: 0 0 .5mm; }
.src { font-size: 6.2pt; color:#000; }
.zh { font-size: 7.1pt; }
.ex { font-size: 7.0pt; }
.ex b { display:inline-block; border:.6pt solid #000; padding:0 .8mm; margin-right:1mm; font-size:6.6pt; }
.kw { font-size: 7pt; columns: 3; column-gap: 4.5mm; }
p, .e { orphans: 2; widows: 2; }
.kwi { break-inside: avoid; margin-bottom: .9mm; }
.kwi b { display:inline-block; min-width: 26mm; }
"""
    idx = build_index()
    idx_html = ('<section class="ch" style="column-span:all"><div class="chhead"><span class="chk">索引</span>'
                '关键词 → PPT 页码　格式为「章:页码」，如 3:45 指第 3 章 PPT 第 45 页<span class="chr">共 %d 条</span></div>'
                '<div class="kw cols">' % len(idx)) + "".join(
        '<div class="kwi"><b>%s</b> %s</div>' % (html.escape(t), html.escape(p)) for t, p in idx) + '</div></section>'
    doc = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>CS5222 PPT 逐页精讲</title><style>{css}</style></head><body>
{cover}
<div class="book">
{''.join(parts)}
{idx_html}
</div>
</body></html>"""
    out = os.path.join(W, "book.html")
    open(out, "w").write(doc)
    cover_doc = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>CS5222 PPT 逐页精讲 · 封面</title><style>{css}</style></head><body>
{cover}
</body></html>"""
    open(os.path.join(W, "cover.html"), "w").write(cover_doc)
    print("wrote", out, len(doc))

build()
