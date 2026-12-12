#!/usr/bin/env python3
"""Build three original layout samples for the open-book style guide v1.1.

Pages: portrait navigation, portrait two-column glossary, landscape three-column
practice cards. This is a layout demonstration, not a course coverage claim.
No lecturer slides, exam questions or font files are included.
Requires reportlab. Default font discovery targets macOS; use --font-root to
point to the same system-font layout elsewhere. This is not yet a portable skill.
There are no equations or cross-page tables in this sample, so those workflows
remain untested. Rebuild: python build_demo.py
"""

from pathlib import Path
import argparse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


RGB = {
    'blue': (27, 79, 138), 'banner': (220, 233, 247),
    'header': (242, 247, 252), 'tint': (251, 253, 255),
    'rule': (201, 215, 229), 'ink': (26, 36, 48),
    'gray': (93, 107, 121), 'red': (176, 58, 46), 'white': (255, 255, 255),
}
C = {k: colors.Color(*(v / 255 for v in rgb)) for k, rgb in RGB.items()}
S = {}
BOXES = []


def setup_fonts(root):
    for name, filename, index in [
        ('Body', 'STHeiti Light.ttc', 1),
        ('Strong', 'STHeiti Medium.ttc', 1),
        ('Song', 'Supplemental/Songti.ttc', 6),
        ('SongBold', 'Supplemental/Songti.ttc', 1),
        ('English', 'Supplemental/Times New Roman.ttf', 0),
        ('EnglishBold', 'Supplemental/Times New Roman Bold.ttf', 0),
        ('Mono', 'Menlo.ttc', 0),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(root / filename), subfontIndex=index))
    for normal, bold in [('Body', 'Strong'), ('Song', 'SongBold'), ('English', 'EnglishBold')]:
        pdfmetrics.registerFontFamily(normal, normal=normal, bold=bold, italic=normal, boldItalic=bold)
    for name, font, size, leading, color in [
        ('body', 'Body', 9.4, 12.6, 'ink'),
        ('small', 'Body', 8.8, 11.8, 'ink'),
        ('head', 'Strong', 9.4, 12.6, 'blue'),
        ('key', 'Strong', 10.6, 13.5, 'blue'),
        ('section', 'Strong', 10.3, 13.5, 'blue'),
        ('title', 'Strong', 18, 23, 'blue'),
        ('meta', 'Body', 7.2, 9.6, 'gray'),
        ('vocab', 'Song', 8.3, 10.624, 'ink'),
        ('exercise', 'Song', 7.8, 9.906, 'ink'),
        ('explain', 'Body', 6.8, 9, 'gray'),
        ('cardhead', 'Strong', 7.6, 10, 'blue'),
        ('tight', 'Body', 7.8, 10.1, 'ink'),
        ('tighthead', 'Strong', 7.8, 10.1, 'blue'),
        ('red', 'Body', 7.8, 10.1, 'red'),
    ]:
        S[name] = ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                                 textColor=C[color], wordWrap='CJK', spaceAfter=0)


def p(content, style='body'):
    obj = Paragraph(content, S[style])
    for fragment in obj.frags:
        face = pdfmetrics.getFont(fragment.fontName).face
        missing = {c for c in getattr(fragment, 'text', '')
                   if not c.isspace() and not face.charToGlyph.get(ord(c))}
        if missing:
            raise ValueError(f'Missing glyphs in {fragment.fontName}: {missing}')
    return obj


def put(c, content, x, y, width, style='body', gap=0):
    obj = p(content, style)
    _, height = obj.wrap(width, 1000)
    obj.drawOn(c, x, y - height)
    return y - height - gap


def section(c, title, x, y, width, tight=False):
    height = 22 if not tight else 19
    c.setFillColor(C['banner'])
    c.rect(x, y - height, width, height, fill=1, stroke=0)
    put(c, title, x + 7, y - 4, width - 14, 'section' if not tight else 'cardhead')
    return y - height - 7


def table(c, rows, widths, x, y, classify=False, tight=False):
    head = 'tighthead' if tight else 'head'
    body = 'tight' if tight else 'body'
    data = [[p(v, head if i == 0 else body) for v in row] for i, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    cmds = [
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BACKGROUND', (0, 0), (-1, 0), C['header']),
        ('LINEBELOW', (0, 0), (-1, -1), 0.45, C['rule']),
        ('LINEBEFORE', (1, 0), (-1, -1), 0.3, C['rule']),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]
    if classify:
        cmds.append(('BACKGROUND', (0, 1), (0, -1), C['tint']))
    t.setStyle(TableStyle(cmds))
    _, height = t.wrap(sum(widths), 1000)
    t.drawOn(c, x, y - height)
    return y - height - 9


def box(c, title, lines, x, y, width, font='small'):
    heights = [p(line, font).wrap(width - 20, 1000)[1] + 4 for line in lines]
    height = 26 + sum(heights) + 4
    c.setStrokeColor(C['rule'])
    c.setLineWidth(0.5)
    c.setFillColor(C['white'])
    c.roundRect(x, y - height, width, height, 3, fill=1, stroke=1)
    c.setFillColor(C['header'])
    c.rect(x + 0.3, y - 22, width - 0.6, 21.7, fill=1, stroke=0)
    put(c, title, x + 7, y - 4, width - 14, 'head')
    cursor = y - 28
    for line in lines:
        c.setFillColor(C['blue'])
        c.circle(x + 7, cursor - 4.5, 1, fill=1, stroke=0)
        cursor = put(c, line, x + 13, cursor, width - 20, font, 4)
    return y - height - 8


def start(c, number, title, subtitle, wide=False):
    size = landscape(A4) if wide else A4
    c.setPageSize(size)
    w, h = size
    left, right = 14 * mm, 12 * mm
    width = w - left - right
    top = h - (12 if wide else 14) * mm
    c.setFont('Body', 7.2)
    c.setFillColor(C['gray'])
    c.drawRightString(w - right, top - 12, 'v1.1 · 2026-12-02')
    y = put(c, title, left, top, width, 'title', 4)
    y = put(c, subtitle, left, y, width, 'small', 9)
    c.setStrokeColor(C['rule'])
    c.setLineWidth(0.45)
    c.line(left, 17 * mm, w - right, 17 * mm)
    put(c, '自编排版示例 · 原创题目与解释 · 不代表课程考试范围', left, 14.5 * mm,
        width - 80, 'meta')
    c.setFillColor(C['blue'])
    c.setFont('Body', 7.2)
    c.drawCentredString(w / 2, 8 * mm, f'{number} / 3')
    c.setFillColor(C['gray'])
    c.drawRightString(w - right, 11 * mm, '2026-12-02')
    return left, y, width


def finish(c, y, name):
    if y < 20 * mm:
        raise ValueError(f'{name}: content enters footer: y={y}')
    print(f'{name}: bottom={y / mm:.1f}mm')
    c.showPage()


def navigation(c):
    x, y, width = start(c, 1, '计算机网络｜分层与链路速查',
                        '示例 C：A4 竖向总览　｜　先找层次 → 查处理动作 → 看答题句')
    y = section(c, '01  五层定位：数据叫什么，主要处理什么？', x, y, width)
    rows = [
        ['层次', '数据名称', '主要任务', '定位信息'],
        ['<b>L5 应用层</b><br/>Application', '<font color="#1B4F8A"><b>message</b></font><br/>应用报文',
         '<b>应用之间的消息与规则</b><br/>网页、邮件、域名解析', '域名 / URL<br/>应用协议'],
        ['<b>L4 传输层</b><br/>Transport', '<font color="#1B4F8A"><b>TCP segment</b><br/><b>UDP datagram</b></font>',
         '<b>进程之间的通信</b><br/>复用 / 分解；可靠传输等', 'port 端口<br/>TCP / UDP'],
        ['<b>L3 网络层</b><br/>Network', '<font color="#1B4F8A"><b>IP datagram</b></font><br/>IP 分组',
         '<b>跨网络交付</b><br/>转发 forwarding；路由 routing', 'IP 地址<br/>router 路由器'],
        ['<b>L2 链路层</b><br/>Link', '<font color="#1B4F8A"><b>frame</b></font><br/>帧',
         '<b>相邻节点之间交付</b><br/>成帧；差错检测；介质接入', 'MAC 地址<br/>switch 交换机'],
        ['<b>L1 物理层</b><br/>Physical', '<font color="#1B4F8A"><b>bits</b></font><br/>比特',
         '<b>在介质上传送比特</b><br/>电、光或无线信号', '信号 / 介质<br/>链路速率'],
    ]
    y = table(c, rows, [84, 109, width - 293, 100], x, y, classify=True)
    y = section(c, '02  两张表：一个找地址，一个找出口', x, y, width)
    gap = 9
    half = (width - gap) / 2
    a = box(c, 'ARP 表｜IP → MAC', [
        '<b>谁使用：</b>主机或路由器的网络接口。',
        '<b>查什么：</b>当前链路下一跳的 MAC。',
        '<b>跨网段：</b>查本地网关的 MAC。',
    ], x, y, half)
    b = box(c, '交换表｜MAC → 端口', [
        '<b>谁使用：</b>二层交换机。',
        '<b>怎样学：</b>源 MAC + 帧的入端口。',
        '<b>怎样发：</b>查目的 MAC 决定出口。',
    ], x + half + gap, y, half)
    y = min(a, b)
    y = section(c, '03  封装：先装传输层，再装网络层，最后成帧', x, y, width)
    y = put(c, 'message → TCP segment / UDP datagram → IP datagram → frame → bits',
            x + 6, y, width - 12, 'head', 5)
    y = put(c, '<b>TCP over IPv4 over Ethernet 示例：</b>应用数据加 TCP 头，再加 IP 头，'
            '最后加 Ethernet 头部与尾部。', x + 6, y, width - 12, 'small', 6)
    y = section(c, '04  跨网段：目的 IP 看终点，目的 MAC 看当前下一跳', x, y, width)
    y = table(c, [
        ['当前链路', '目的 IP', '目的 MAC'],
        ['A → 网关 R', '远端主机 B 的 IP', '网关 R 入接口的 MAC'],
        ['R → B（直连）', '远端主机 B 的 IP', 'B 的 MAC'],
    ], [110, 170, width - 280], x, y)
    y = put(c, '<font color="#B03A2E"><b>易错：远端 B 的 IP 不会让第一跳帧直接使用 B 的 MAC。</b></font>',
            x + 5, y, width - 10, 'small', 5)
    y = put(c, '<b>英文答题句：</b>ARP resolves the local gateway’s MAC address because the gateway '
            'is the next hop on the local link.', x + 5, y, width - 10, 'small', 5)
    y = put(c, '场景假设：A → R → B；无 NAT，R 与 B 直连。内容为自编教学示例。',
            x + 5, y, width - 10, 'meta')
    finish(c, y, 'navigation')


TERMS = [
    ('A', 'access point', 'AP；无线接入点', '让无线主机接入局域网。', 'AP ≠ Internet 本身；接入与跨网转发是不同角色。'),
    ('A', 'ARP', '地址解析协议', '在本地链路把下一跳 IP 解析为 MAC。', '跨网段先找网关的 MAC。'),
    ('B', 'beacon', '信标帧', 'AP 定期发送的网络发现信息。', '被动扫描：主机等待并监听 beacon。'),
    ('B', 'broadcast', '广播', '向所在广播域中的所有节点发送。', 'ARP 请求通常广播；路由器隔离广播域。'),
    ('C', 'carrier sensing', '载波侦听', '发送前判断无线信道是否正在被使用。', '能听到信道空闲，不等于接收端一定没有干扰。'),
    ('C', 'collision', '碰撞', '多个发送造成接收端无法正确解码。', '隐藏终端例中，碰撞发生在共同接收者。'),
    ('D', 'datagram', '数据报', '带有协议头的独立数据单元。', '看限定词：IP datagram 与 UDP datagram 所属层不同。'),
    ('D', 'DIFS', 'DCF Interframe Space', 'DCF 帧间间隔，用于普通竞争发送。', 'DIFS 比 SIFS 长；不要把两者当作随机退避时长。'),
    ('F', 'flooding', '泛洪', '目的端口未知时，向允许的其他端口复制帧。', '入端口不再发回；须遵守 VLAN 与端口转发状态。'),
    ('F', 'frame', '帧', '链路层的数据单位。', 'Ethernet 帧包含头部、载荷和用于检错的尾部。'),
    ('G', 'gateway', '网关', '此处指主机到其他网段的下一跳路由器。', '默认网关用于没有更具体匹配路由的目的地。'),
    ('H', 'hidden terminal', '隐藏终端', '两个发送者互相听不到，却都能到达同一接收者。', 'A 与 C 互相隐藏，不代表 B 听不到它们。'),
    ('I', 'IP address', 'IP 地址', '网络层用于寻址与转发的地址。', '目的 IP 指向最终网络层目的地；本例无 NAT。'),
    ('L', 'link', '链路', '把相邻通信节点连接起来的传输关系。', '链路层关注当前这一跳。'),
    ('M', 'MAC address', 'MAC 地址', '链路层用于识别接口的地址。', '跨过路由器后，链路帧通常需要重新封装。'),
    ('N', 'next hop', '下一跳', '当前节点准备直接交付给的下一个节点。', '远端目的地与本地下一跳不是同一个概念。'),
    ('P', 'port', '端口', '根据上下文，可指传输层端口或交换机物理端口。', 'TCP/UDP port 与 switch port 要区分。'),
    ('P', 'probe request', '探测请求', '主机主动发送，用于发现可用无线网络。', '主动扫描：先发 probe request，再接收响应。'),
    ('R', 'router', '路由器', '根据网络层目的地址选择下一跳。', '本页的简单场景中，转发时更换链路层封装。'),
    ('S', 'self-learning', '自学习', '交换机从收到帧的源 MAC 与入端口学习映射。', '不是根据目的 MAC 来学习该帧从哪里来。'),
    ('S', 'SIFS', 'Short Interframe Space', '短帧间间隔，用于 ACK 等立即响应。', 'SIFS < DIFS，使响应帧能先于普通竞争发送。'),
    ('S', 'switch', '交换机', '这里指按目的 MAC 转发帧的二层交换机。', '学源地址，查目的地址；未知时按规则泛洪。'),
    ('U', 'unicast', '单播', '向一个指定接收者发送。', 'ARP 正常应答通常单播给请求者。'),
    ('W', 'wireless / mobility', '无线 / 移动性', '无线描述接入介质；移动性描述位置或接入点变化。', '电脑不动且一直连同一个 Wi-Fi，体现 wireless。'),
]


def glossary(c):
    x, y, width = start(c, 2, '计算机网络｜术语查检示例',
                        '示例 A：A4 竖向双栏　｜　英文术语 → 中文释义 → 一句用法 → 易混提醒')
    gap = 14
    cw = (width - gap) / 2
    bottoms = []
    for col in range(2):
        xx = x + col * (cw + gap)
        yy = y
        previous = None
        for letter, word, zh, definition, note in TERMS[col * 12:(col + 1) * 12]:
            if previous != letter:
                c.setFillColor(C['banner'])
                c.rect(xx, yy - 14, cw, 14, fill=1, stroke=0)
                put(c, letter, xx + 6, yy - 1, cw - 12, 'head')
                yy -= 14 + 2 * mm
                previous = letter
            yy = put(c, word, xx, yy, cw, 'head', 2)
            yy = put(c, f'<b>{zh}</b>　{definition}', xx, yy, cw, 'vocab', 2)
            yy = put(c, note, xx, yy, cw, 'explain', 6)
            c.setStrokeColor(C['rule'])
            c.setLineWidth(0.45)
            c.line(xx, yy + 3, xx + cw, yy + 3)
        bottoms.append(yy)
    finish(c, min(bottoms), 'glossary')


QUESTIONS = [
    ('Q-01', '封装顺序', 'Place TCP segment, IP datagram and Ethernet frame in encapsulation order.',
     '把这三个数据单位按封装顺序排列。',
     ['TCP segment carries application data and a TCP header.',
      'The IP datagram carries the TCP segment as its payload.',
      'The Ethernet frame carries the IP datagram on the current link.'],
     ['先看层次：传输层 → 网络层 → 链路层。', '每往下一层，加上该层需要的控制信息。',
      '在 Ethernet 中，帧还有用于检错的尾部。'],
     'segment → datagram → frame；先区分层次，再写包装。',
     '这里限定 TCP over IP over Ethernet；不要把所有协议都套进这一条链。'),
    ('Q-02', 'ARP 与下一跳', 'A sends to B in another subnet through router R. Whose MAC address does A resolve?',
     'A 要经 R 发给远端 B；A 应查询谁的 MAC？',
     ['A resolves the MAC address of R’s interface on A’s local link.',
      'The frame is addressed to R, while the IP destination remains B.',
      'R receives the frame, processes the IP packet and forwards it.'],
     ['先判断 B 是否与 A 在同一子网。', '跨网段时，由本地链路的下一跳接收当前帧。',
      '本题下一跳是 R，不是远端 B。'],
     'MAC 看当前下一跳；IP 看最终目的地。',
     '假设无 NAT、没有代理 ARP，且路由已确定。'),
    ('Q-03', '交换机自学习', 'A frame from C to D arrives on port 3. D is unknown. What does the switch learn and do?',
     '源为 C、目的为 D 的帧从端口 3 进入；D 未知。',
     ['The switch learns C → port 3 from the source MAC address.',
      'It looks up the destination MAC address D.',
      'If D is unknown, it floods to eligible ports except port 3.'],
     ['学习依据：帧的源 MAC + 接收这个帧的端口。', '转发依据：查目的 MAC 对应的端口。',
      '查不到目的项，才按当前 VLAN 的转发规则泛洪。'],
     '学源，查目的；未知泛洪，不发回入端口。',
     '这里假设普通单播帧，无端口安全或其他过滤规则。'),
    ('Q-04', '已知目的端口', 'A unicast frame arrives on port 2. Its destination is also learned on port 2. What happens?',
     '目的地址的已知出口与入端口相同，该怎么办？',
     ['The switch refreshes the source entry using the arrival port.',
      'The destination lookup indicates the same port as the input.',
      'The frame is filtered rather than forwarded back to that port.'],
     ['先学习源地址；不要因随后过滤而跳过学习。', '目的设备位于入端口所连接的同一侧。',
      '交换机无需再把该帧发回原来的链路。'],
     '目的出口 = 入端口：过滤；未知目的才泛洪。',
     '“过滤”指该帧不再从其他端口转发，不表示整条链路被禁用。'),
    ('Q-05', '隐藏终端', 'A and C cannot hear each other. Both transmit to B at the same time. Where can a collision occur?',
     'A、C 互相听不到，但都能向 B 发送。',
     ['A may sense an idle channel because it cannot hear C.',
      'C may make the same decision because it cannot hear A.',
      'Their simultaneous transmissions can interfere at receiver B.'],
     ['隐藏的是两个发送者彼此的存在。', '两边都认为可以发送，却在共同接收处重叠。',
      '本题关键位置是 B，不是 A 或 C。'],
     '互相听不到的发送者，共同干扰一个接收者。',
     '这是教学模型；实际能否解码还取决于信号强度与接收条件。'),
    ('Q-06', '退避与帧间间隔', 'A station has three backoff slots left when the channel becomes busy. What should it do?',
     '退避计数剩 3 个时隙，信道突然忙了。',
     ['Freeze the remaining backoff counter while the channel is busy.',
      'After the channel is idle for DIFS, resume the remaining countdown.',
      'Transmit when the counter reaches zero; an immediate ACK uses SIFS.'],
     ['忙时暂停，保留剩余计数，不立刻发送。', '按基本 DCF 场景，等空闲持续 DIFS 后继续。',
      'SIFS 比 DIFS 短，使 ACK 等响应先获得发送机会。'],
     '忙则暂停；DIFS 后续数；ACK 等 SIFS。',
     '这里只示范基本 DCF 过程；错误帧等条件有额外规则。'),
]


def question(c, q, x, y, width):
    ident, topic, stem, zh, english_steps, chinese_steps, key, note = q
    chunks = [(stem, 'English', 'exercise'), (zh, None, 'explain')]
    for i, (en, cn) in enumerate(zip(english_steps, chinese_steps), 1):
        chunks.append((f'{i}. {en}', 'English', 'exercise'))
        chunks.append((cn, None, 'exercise'))
    chunks += [(f'<b>得分点：</b>{key}', None, 'red'),
               (f'注：{note}', None, 'explain')]
    prepared = [(f'<font name="{font}">{text}</font>' if font else text, sty)
                for text, font, sty in chunks]
    height = 23 + sum(p(text, sty).wrap(width - 14, 1000)[1] + 4
                      for text, sty in prepared) + 3
    c.setFillColor(C['white'])
    c.setStrokeColor(C['rule'])
    c.setLineWidth(0.5)
    c.roundRect(x, y - height, width, height, 2, fill=1, stroke=1)
    c.setFillColor(C['header'])
    c.rect(x + 0.25, y - 18, width - 0.5, 17.75, fill=1, stroke=0)
    put(c, f'<font name="Mono">{ident}</font>  {topic}', x + 6, y - 3, width - 12, 'cardhead')
    c.setFont('Body', 6.1)
    c.setFillColor(C['gray'])
    c.drawRightString(x + width - 6, y - 12, '自编示例')
    cursor = y - 23
    for text, sty in prepared:
        cursor = put(c, text, x + 7, cursor, width - 14, sty, 4)
    BOXES.append((ident, round(height, 1), round(y - height, 1)))
    return y - height - 7


def exercises(c):
    x, y, width = start(c, 3, '计算机网络｜典型问答与得分点',
                        '示例 B：A4 横向三栏　｜　英文题干 → 中文提示 → 编号答案 → 关键得分点', True)
    gap = 12
    cw = (width - 2 * gap) / 3
    bottoms = []
    for col in range(3):
        yy = y
        xx = x + col * (cw + gap)
        for q in QUESTIONS[col * 2:(col + 1) * 2]:
            yy = question(c, q, xx, yy, cw)
        bottoms.append(yy)
    finish(c, min(bottoms), 'exercises')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font-root', type=Path, default=Path('/System/Library/Fonts'))
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('开卷材料_三种版式示例.pdf'))
    args = parser.parse_args()
    setup_fonts(args.font_root)
    c = canvas.Canvas(str(args.output), pagesize=A4, pageCompression=1)
    c.setTitle('开卷材料排版示例：导航、词汇、习题')
    c.setAuthor('Original study-layout demonstration')
    navigation(c)
    glossary(c)
    exercises(c)
    c.save()
    print('Cards:', BOXES)
    print('Written:', args.output)


if __name__ == '__main__':
    main()
