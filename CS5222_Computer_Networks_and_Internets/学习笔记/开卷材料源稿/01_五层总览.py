"""CS5222 printable front sheet, A4 portrait.

Course facts checked against local cha1-7 on 2026-12-01; this revision
reorganizes the existing sheet without adding course scope.
Style reference: 开卷材料/CS5222_习题汇编.pdf, pp. 1 and 8.
The main table is deliberately limited to layer / PDU / task / identifier.
Protocol topics, encapsulation and per-hop addressing have separate blocks.
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / '开卷材料' / '00_CS5222_五层模型与全课导航.pdf'

# Sans-serif Chinese throughout, using the Simplified Chinese Heiti faces.
for name, filename in [('Body', 'STHeiti Light.ttc'),
                       ('BodyBold', 'STHeiti Medium.ttc'),
                       ('Title', 'STHeiti Medium.ttc')]:
    pdfmetrics.registerFont(TTFont(name, '/System/Library/Fonts/' + filename,
                                  subfontIndex=1))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold',
                            italic='Body', boldItalic='BodyBold')

# Exercise palette, with a lighter full-width section background per user request.
NAVY = colors.HexColor('#1B4F8A')
BLUE = colors.HexColor('#1B4F8A')
BANNER = colors.HexColor('#DCE9F7')
RED = colors.HexColor('#B03A2E')
INK = colors.HexColor('#1A2430')
MUTED = colors.HexColor('#5D6B79')
RULE = colors.HexColor('#C9D7E5')
PALE = colors.HexColor('#F2F7FC')
TINT = colors.HexColor('#FBFDFF')
WHITE = colors.white
W, H = A4
M = 28
CW = W - M * 2

BASE = ParagraphStyle('body', fontName='Body', fontSize=9.4, leading=12.4,
                      textColor=INK, wordWrap='CJK', spaceAfter=0)
SMALL = ParagraphStyle('small', parent=BASE, fontSize=8.8, leading=11.8)
BOLD = ParagraphStyle('bold', parent=BASE, fontName='BodyBold', textColor=NAVY)
SECTION_HEAD = ParagraphStyle('section', parent=BOLD, fontSize=10.3,
                              leading=13, textColor=NAVY)
LABEL = ParagraphStyle('label', parent=BOLD, fontSize=10.6, leading=13)
PDU = ParagraphStyle('pdu', parent=BOLD, fontSize=10.6, leading=13.4)


def p(text, style=BASE):
    para = Paragraph(text, style)
    for fragment in para.frags:
        face = pdfmetrics.getFont(fragment.fontName).face
        missing = {ch for ch in getattr(fragment, 'text', '')
                   if not ch.isspace() and not face.charToGlyph.get(ord(ch))}
        if missing:
            raise RuntimeError(f'Missing glyphs in {fragment.fontName}: {missing}')
    return para


def text(c, content, x, top, width, style=BASE):
    para = p(content, style)
    _, height = para.wrap(width, H)
    para.drawOn(c, x, top - height)
    return top - height


def bar(c, title, top):
    c.setFillColor(BANNER)
    c.rect(M, top - 21, CW, 21, fill=1, stroke=0)
    text(c, title, M + 8, top - 4, CW - 16, SECTION_HEAD)
    return top - 27


def table(c, rows, widths, top, *, header=True, first_column=False, padding=6):
    tab = Table(rows, colWidths=widths, hAlign='LEFT')
    commands = [
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), padding),
        ('RIGHTPADDING', (0, 0), (-1, -1), padding),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LINEBELOW', (0, 0), (-1, -1), .45, RULE),
        ('LINEBEFORE', (1, 0), (-1, -1), .3, RULE),
    ]
    if header:
        commands.append(('BACKGROUND', (0, 0), (-1, 0), PALE))
    if first_column:
        commands.append(('BACKGROUND', (0, 1), (0, -1), TINT))
    tab.setStyle(TableStyle(commands))
    _, height = tab.wrap(sum(widths), H)
    tab.drawOn(c, M, top - height)
    return top - height


def card(c, title, items, x, top, width, height):
    c.setStrokeColor(RULE)
    c.setLineWidth(.5)
    c.setFillColor(WHITE)
    c.roundRect(x, top - height, width, height, 3, fill=1, stroke=1)
    c.setFillColor(PALE)
    c.rect(x + .3, top - 20, width - .6, 19.7, fill=1, stroke=0)
    cursor = text(c, title, x + 7, top - 3, width - 14, BOLD) - 7
    for item in items:
        # A dedicated bullet gutter makes each item visibly separate.
        c.setFillColor(BLUE)
        c.circle(x + 8, cursor - 5.3, 1.1, fill=1, stroke=0)
        cursor = text(c, item, x + 14, cursor, width - 21, SMALL) - 2
    if cursor < top - height + 3:
        raise RuntimeError(f'Card overflow: {title}: {cursor=}, bottom={top-height}')


def build():
    c = canvas.Canvas(str(OUTPUT), pagesize=A4, pageCompression=1)
    c.setTitle('CS5222 五层模型与全课导航')
    c.setAuthor('Personal study notes')
    c.setSubject('Readable front sheet: layers, PDU, protocols and per-hop addressing')
    top = H - 25
    title = ParagraphStyle('title', parent=BOLD, fontName='Title', fontSize=19,
                           leading=25)
    top = text(c, 'CS5222 五层模型与全课导航', M, top, CW, title) - 4
    top = text(c, '先查层次与数据名称 → 再找协议与题型　｜　Internet 五层模型',
               M, top, CW, SMALL) - 10

    top = bar(c, '01  五层定位：这一层处理什么？数据叫什么？', top)
    rows = [[p(v, BOLD) for v in ['层次 / 章节', '数据名称 PDU', '主要任务', '识别信息 / 设备']]]
    layers = [
        ('<b>L5 应用层</b><br/>Application · ch2',
         '<b>message</b><br/>应用报文',
         '<b>应用之间的消息与规则</b><br/>网页、邮件、域名解析等',
         '<b>域名 / URL</b>：应用命名<br/>在端系统的应用进程中实现'),
        ('<b>L4 传输层</b><br/>Transport · ch3',
         '<b>TCP segment</b><br/><b>UDP datagram</b>',
         '<b>进程之间的端到端通信</b><br/>复用/分解；TCP 提供可靠传输<br/>TCP 流量控制与拥塞控制',
         '<b>port 端口：16 位</b><br/>TCP 连接：源/目的 IP<br/>及源/目的端口（四元组）'),
        ('<b>L3 网络层</b><br/>Network · ch4-5',
         '<b>IP datagram</b><br/>也称 IP packet',
         '<b>主机之间的跨网络交付</b><br/>forwarding：查表逐包转发<br/>routing：计算路径、建表',
         '<b>IP 地址 + 子网前缀</b><br/>IPv4：32 位；IPv6：128 位<br/><b>router 路由器</b>'),
        ('<b>L2 链路层</b><br/>Link · ch6 / ch7',
         '<b>frame</b><br/>帧',
         '<b>同一链路的相邻节点交付</b><br/>成帧 framing、差错检测<br/>共享介质接入；部分链路可靠传输',
         '<b>MAC 地址：常见 48 位</b><br/><b>switch 二层交换机</b><br/>Wi-Fi：链路层 + 物理层'),
        ('<b>L1 物理层</b><br/>Physical · ch1/7',
         '<b>bits</b><br/>比特',
         '<b>在介质上传送比特</b><br/>电信号、光信号、无线信号',
         '<b>R</b>：链路速率；<b>s</b>：传播速度<br/><b>hub / repeater</b>'),
    ]
    for row in layers:
        rows.append([p(v, SMALL if i == 0 else PDU if i == 1 else BASE)
                     for i, v in enumerate(row)])
    top = table(c, rows, [94, 105, 174, CW - 373], top, first_column=True) - 8

    top = bar(c, '02  协议与题型：知识分组与练习入口', top)
    gap = 8
    half = (CW - gap) / 2
    # Compact topic groups: one bullet per operation; lookup references in titles.
    card(c, 'L5 应用  |  ch2 · T3 / T4', [
        '<b>网页 / 域名：</b>HTTP（RTT、cache）；DNS 查询',
        '<b>文件 / 邮件：</b>FTP；SMTP；POP3 / IMAP',
        '<b>分发：</b>C/S、P2P、BitTorrent、视频流、CDN',
    ], M, top, half, 72)
    card(c, 'L4 传输  |  ch3 · T5-T8', [
        '<b>可靠传输：</b>rdt、停止等待、GBN / SR',
        '<b>TCP：</b>Seq / ACK、重传、定时器、建立/释放',
        '<b>窗口：</b>rwnd / cwnd、慢启动、拥塞避免 / AIMD',
    ], M + half + gap, top, half, 72)
    top -= 78
    card(c, 'L3 网络  |  ch4-5 · T9 / T10', [
        '<b>地址 / 转发：</b>CIDR、子网、最长前缀、分片、NAT',
        '<b>路由：</b>LS / Dijkstra；DV / Bellman-Ford',
        '<b>控制：</b>OSPF、BGP；SDN / OpenFlow；ICMP',
        '<b>移动性 ch7：</b>home / care-of 地址、直接/间接路由',
    ], M, top, half, 85)
    card(c, 'L2 链路  |  ch6-7 · T11 / T12', [
        '<b>检错 / 接入：</b>parity、CRC；ALOHA、CSMA/CD',
        '<b>分配介质：</b>TDMA / FDMA / CDMA；polling / token',
        '<b>LAN：</b>Ethernet、ARP；自学习、泛洪、VLAN',
        '<b>Wi-Fi：</b>802.11、CSMA/CA、RTS/CTS、隐藏终端',
    ], M + half + gap, top, half, 85)
    top -= 91

    top = bar(c, '03  封装顺序：Ethernet 含 MAC 头部与 CRC 尾部', top)
    chain = ('<b>message → TCP segment / UDP datagram → '
             'IP datagram → frame → bits</b>')
    top = text(c, chain, M + 5, top, CW - 10, BOLD) - 4
    top = text(c, '<b>IP datagram</b> = IP 头 + TCP / UDP 数据；'
               '<b>Ethernet frame</b> = MAC 头 + 载荷 + CRC 尾。',
               M + 5, top, CW - 10, SMALL) - 3
    top = text(c, '<font color="#B03A2E"><b>记住：frame 直接装 IP datagram；TCP segment 在它里面。</b></font>'
               'ARP 也可直接装在链路帧内。', M + 5, top, CW - 10, SMALL) - 9

    top = bar(c, '04  跨 LAN：目的 IP 指向最终 B，目的 MAC 指向本地下一跳', top)
    rows = [[p(v, BOLD) for v in ['当前一跳', '源 IP → 目的 IP', '源 MAC → 目的 MAC']],
            [p('A → R'), p('<b>A → B</b>'), p('A → R 的入接口')],
            [p('R → B'), p('<b>A → B</b>'), p('R 的出接口 → B')]]
    top = table(c, rows, [85, 150, CW - 235], top, padding=7) - 4
    top = text(c, '<font color="#B03A2E"><b>ARP：同子网查 B 的 MAC；跨子网查网关的 MAC。</b></font>'
               '请求广播，回复通常单播。', M + 5, top, CW - 10, SMALL) - 2
    top = text(c, '本例无 NAT：源/目的 IP 保持 A/B；每经过路由器更换链路帧，TTL 更新。',
               M + 5, top, CW - 10, SMALL) - 7

    c.setFillColor(PALE)
    c.rect(M, top - 49, CW, 49, fill=1, stroke=0)
    cursor = text(c, '<b>跨层易混：</b>DNS、DHCP、SNMP 都属应用层；DHCP 用 UDP，BGP 消息用 TCP。',
                  M + 7, top - 5, CW - 14, SMALL) - 2
    cursor = text(c, 'OSPF / ICMP 直接装入 IP；ARP 直接装入链路帧。主机用五层；路由器转发至 L3；二层交换机至 L2。',
                  M + 7, cursor, CW - 14, SMALL) - 2
    cursor = text(c, '<b>ch1 横向概念 · T1/T2：</b>电路/分组交换；存储转发；四类时延；瓶颈吞吐、丢包与安全。',
                  M + 7, cursor, CW - 14, SMALL)
    if cursor < top - 47:
        raise RuntimeError(f'Cross-layer box overflow: {cursor:.1f}')
    top -= 49

    if top < 36:
        raise RuntimeError(f'Page overflow: {top:.1f} pt; expected >=36 pt')
    c.setStrokeColor(RULE)
    c.setLineWidth(.5)
    c.line(M, 27, W - M, 27)
    foot = ParagraphStyle('foot', parent=SMALL, fontSize=7.3, leading=9, textColor=MUTED)
    text(c, '自编主干导航 · 依据本课 cha1-7；详细公式、协议步骤与推导查后续材料。',
         M, 21, CW - 77, foot)
    c.setFillColor(NAVY)
    c.setFont('BodyBold', 7.3)
    c.drawRightString(W - M, 13, '2026-12-01 | 01')
    c.showPage()
    c.save()
    print(f'Content bottom: {top:.1f} pt; output: {OUTPUT}')


if __name__ == '__main__':
    build()
