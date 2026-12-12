"""CS5351 drawing handout; local, reproducible ReportLab source.

Sources: local review slides 7-12; Quiz Reference 35-38, 48-50;
RE p21; QA pp79-87; examination notice 2026-12-03.
All case diagrams are teaching adaptations, not disclosed examination answers.
"""
from pathlib import Path
import math
import re
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '开卷材料' / 'CS5351_架构画图教程与案例.pdf'
# Extract the SC face from macOS TTCs so ReportLab embeds real Heiti weights.
from fontTools.ttLib import TTFont as FontToolsFont
import tempfile
for weight in ['Light','Medium']:
    fp = Path(tempfile.gettempdir()) / ('CS5351-Heiti-' + weight + '.ttf')
    FontToolsFont('/System/Library/Fonts/STHeiti ' + weight + '.ttc',fontNumber=1).save(fp)
    pdfmetrics.registerFont(TTFont('CJK' if weight == 'Light' else 'CJKMedium', str(fp)))
W, H = landscape(A4)
BLUE = colors.HexColor('#1B4F8A')
INK = colors.HexColor('#1A2430')
MUTED = colors.HexColor('#5D6B79')
PALE = colors.HexColor('#F2F7FC')
LINE = colors.HexColor('#C9D7E5')
WHITE = colors.white
LEFT, GAP, CW = 37, 18, 244
XS = [LEFT + i*(CW+GAP) for i in range(3)]
SPAN = 2*CW+GAP
TEXT_LOG = []
TOTAL_PAGES = 5
c = canvas.Canvas(str(OUT), pagesize=(W,H), pageCompression=1)
c.setTitle('CS5351 架构画图教程与案例')
c.setAuthor('CS5351 revision notes')

def para(x,t,w,txt,size=9.0,lead=12.3,color=INK,align=0):
    txt=txt.replace('’', "'")
    style = ParagraphStyle('p',fontName='CJK',fontSize=size,leading=lead,
                           textColor=color,wordWrap='CJK' if re.search(r'[\u3400-\u9fff]',txt) else 'LTR',alignment=align)
    if color == BLUE: style.fontName = 'CJKMedium'
    p=Paragraph(txt,style)
    _,h=p.wrap(w,1000)
    assert t+h < H-29, (PAGE,txt[:60],t,h)
    p.drawOn(c,x,H-t-h)
    TEXT_LOG.append((PAGE,re.sub('<[^>]+>','',txt)))
    return t+h

def heading(x,t,w,txt):
    c.setFillColor(colors.HexColor('#DCE9F7'))
    c.rect(x,H-t-25,w,25,fill=1,stroke=0)
    para(x+8,t+5,w-16,txt,10.2,14,BLUE)
    return t+31

def block(x,t,w,title,body):
    t=heading(x,t,w,title)
    return para(x,t,w,body)+9

def note(x,t,w,txt):
    return para(x,t,w,txt,8.5,12.4,MUTED)

def box(x,t,w,h,title,body='',fill=WHITE,kind='software'):
    # Shapes convey role without colour. This is a teaching legend, not UML.
    c.setStrokeColor(colors.black);c.setLineWidth(.8);c.setFillColor(WHITE)
    if kind == 'human':
        c.ellipse(x,H-t-h,x+w,H-t,fill=1,stroke=1)
    elif kind == 'store':
        rim=7
        c.rect(x,H-t-h+rim/2,w,h-rim,fill=1,stroke=0)
        c.line(x,H-t-rim/2,x,H-t-h+rim/2)
        c.line(x+w,H-t-rim/2,x+w,H-t-h+rim/2)
        c.ellipse(x,H-t-rim,x+w,H-t,fill=1,stroke=1)
        pth=c.beginPath()
        pth.moveTo(x,H-t-h+rim/2)
        pth.curveTo(x,H-t-h-rim/6,x+w,H-t-h-rim/6,x+w,H-t-h+rim/2)
        c.drawPath(pth)
    else:
        c.rect(x,H-t-h,w,h,fill=1,stroke=1)
    style=ParagraphStyle('node',fontName='CJKMedium',fontSize=9.3,leading=10.5 if h<=41 else 12,
                         textColor=colors.black,alignment=1,wordWrap='CJK')
    text=title+('<br/><font color="#1A2430" size="8.5">'+body+'</font>' if body else '')
    inner_w=w*.72 if kind=='human' else w-12
    p=Paragraph(text,style);_,ph=p.wrap(inner_w,h)
    assert ph <= h-(13 if kind=='store' else 7), (PAGE,title,ph,h)
    top=t+9+(h-13-ph)/2 if kind=='store' else t+(h-ph)/2
    p.drawOn(c,x+(w-inner_w)/2,H-top-ph)
    TEXT_LOG.append((PAGE,re.sub('<[^>]+>','',text)))
    return dict(x=x,t=t,w=w,h=h)

def pt(b,side):
    return {'T':(b['x']+b['w']/2,b['t']),
            'B':(b['x']+b['w']/2,b['t']+b['h']),
            'L':(b['x'],b['t']+b['h']/2),
            'R':(b['x']+b['w'],b['t']+b['h']/2)}[side]

def arrow(points,label='',label_pos=None,label_w=110,both=False,dash=False):
    c.setStrokeColor(colors.black);c.setFillColor(colors.black);c.setLineWidth(.85)
    if dash:c.setDash(3,2)
    path=c.beginPath();path.moveTo(points[0][0],H-points[0][1])
    for x,t in points[1:]:path.lineTo(x,H-t)
    c.drawPath(path)
    c.setDash()
    def head(a,b):
        angle=math.atan2(b[1]-a[1],b[0]-a[0]);length=5
        x,t=b
        p=c.beginPath();p.moveTo(x,H-t)
        for off in [-.45,.45]:
            p.lineTo(x-length*math.cos(angle+off),H-(t-length*math.sin(angle+off)))
        p.close();c.drawPath(p,fill=1,stroke=0)
    head(points[-2],points[-1])
    if both:head(points[1],points[0])
    if label:
        x,t=label_pos
        st=ParagraphStyle('label',fontName='CJK',fontSize=7.4,leading=9.8,
                          textColor=colors.black,alignment=0,wordWrap='LTR')
        p=Paragraph(label,st);_,ph=p.wrap(label_w,60)
        p.drawOn(c,x,H-t-ph)
        TEXT_LOG.append((PAGE,re.sub('<[^>]+>','',label)))

def start(n,title,subtitle):
    global PAGE
    PAGE=n
    c.setFont('CJK',7.2); c.setFillColor(BLUE)
    c.drawString(LEFT,H-31,'CS5351 · 架构画图教程与案例')
    c.drawRightString(W-24,H-31,'2026-12-03 · 紧凑手画版')
    para(LEFT,42,W-LEFT-26,title,15,18,BLUE)
    para(LEFT,66,W-LEFT-26,subtitle,8.8,12.5,MUTED)
    c.setStrokeColor(LINE);c.line(LEFT, H-82,W-24,H-82)

def finish(source):
    c.setStrokeColor(LINE);c.line(LEFT,31,W-24,31)
    c.setFont('CJK',7.2);c.setFillColor(MUTED)
    c.drawString(LEFT,19,source)
    c.drawCentredString(W/2,7,f'{PAGE} / {TOTAL_PAGES}')
    c.showPage()

def slim(x,t,w,title,kind='software',h=24):
    return box(x,t,w,h,title,kind=kind)

def roles(x,t,w,items):
    for name,en,zh in items:
        t=para(x,t,w,'<font name="CJKMedium">'+name.split()[0]+'</font> '+en,8.2,10.5)
        t=para(x,t,w,zh,7.6,9.5,MUTED)+3
    return t

# D1 combines the old D1 and D5: compact worked example, no duplicate giant diagram.
start(1,'D1 从题干到手画：一个完整入门例子','紧凑版｜D1 起步与案例；D2 三种核心模式；D3 组合与CI/CD；D4 课内架构补练；D5 需求模型。')
x=XS[0];t=92
t=block(x,t,CW,'考场任务与查询顺序',
 'Section B 给架构 G；按指定 tactics/patterns 画 H 并解释。Architecting 共22分，包含图和解释。12-03公告：纸质参考资料，用笔在发放纸上画 H。<br/>'
 '先读题干与附录 → 圈职责 → D2选模式 → 换案例名 → 连交互 → 查旁路。')
t=block(x,t,CW,'本题：为什么 G 不合适？',
 '教学题：G 把 AI 建议直接存成最终决定。新要求：转入人审的理赔须由人工判断，保存决定与证据。用 Human Review Checkpoint 画 H。<br/>'
 'G：AI Reader → Final Decision Store<br/>问题：AI 绕过了 Human Authority。')
t=heading(x,t,CW,'落笔只做六步')
for s in ['① 准入门：判断能否进入人审路径。','② 队列：人工忙时先存住申请。','③ 工作台：展示证据、接收人工操作。','④ 人工审核人：作本题指定的最终判断。','⑤ 决定存储：保留人工决定及证据。','⑥ 在前面接AI，标箭头，检查不能直达存储。']:
 t=para(x,t,CW,s,8.5,11.5)+4
t=heading(x,t+3,CW,'图例与使用边界')
t=para(x,t,CW,'矩形＝软件（含队列）；椭圆＝人工；圆柱＝实际存储。箭头旁文字不加框。相同软件可用相同形状。<br/>本册图例不是强制UML规范；具体case、模式组合和细则仍按题干。',8.4,11.2)

x=XS[1];heading(x,92,CW,'H：紧凑手画图，职责见右列')
note(x,124,CW,'先读框名与箭头。名称前数字对应右列职责。')
ns=[]
for y,title,kind in [(157,'1 AI Reader','software'),(204,'2 Review Admission Gate','software'),(251,'3 Claim Review Queue','software'),(298,'4 Review Workspace','software'),(364,'5 Human Reviewer','human'),(424,'6 Claim Decision Store','store')]:
 ns.append(slim(x+26,y,188,title,kind,30 if kind=='store' else 25))
for i,lab in enumerate(['evidence + advice','admitted claim','claim + evidence']):
 arrow([pt(ns[i],'B'),pt(ns[i+1],'T')],lab,(x+126,ns[i]['t']+29),114)
arrow([(x+143,323),(x+143,364)],'review information',(x+149,333),94)
arrow([(x+97,364),(x+97,323)],'reviewer action',(x+6,333),86)
arrow([pt(ns[4],'B'),pt(ns[5],'T')],'human decision + evidence',(x+126,397),114)
t=block(x,474,CW,'两分钟起步',
 '先遮住图：画一个 Claim Review Queue 框。职责写右列③；再连一条到 Review Workspace 的箭头，标 claim + evidence。')
note(x,t,CW,'这里只演示指定人审路径，不能推成“所有理赔均须人工审核”。')

x=XS[2];t=heading(x,92,CW,'完整英文职责：可直接照写')
t=roles(x,t,CW,[
 ('① AI Reader','Reads documents and suggests a possible claim outcome.','AI只给建议。'),
 ('② Admission Gate','Checks whether the claim can enter human review.','对应 Automation Boundary，不是权限门。'),
 ('③ Review Queue','Holds claims that are waiting for human review.','对应 Review Queue；忙时暂存。'),
 ('④ Workspace','Shows evidence and captures the human reviewer’s action.','对应 Reviewer Workspace。'),
 ('⑤ Human Reviewer','Reviews evidence and makes the final human decision.','对应 Human Authority。'),
 ('⑥ Decision Store','Stores the human decision and the required evidence.','对应 Decision Recorder。')])
t=heading(x,t+5,CW,'图后解释与自查')
t=para(x,t,CW,'AI gives advice, but the human reviewer makes the final decision.<br/>The store keeps the human decision and its evidence.<br/><br/>自查：人未决定能否直接出最终结果？不能。人忙放哪？Queue。决定存哪？Store。',8.4,11.4)
note(x,t+7,CW,'已公布三模式见D2；D4–D5为课程补练，未确认期末单独手画，也不保证覆盖未知变式。')
finish('依据：review 第7-11张、12-03考试公告。案例为教学模拟；旧D1与D5合并，英文职责移到图旁。')

# D2: three complete patterns on one page; role names in slim boxes, sentences directly below.
start(2,'D2 三种核心模式：看触发词，找组件与边界','框内数字与下方职责一一对应。英文职责紧挨图列出，画答卷时可放回框内或作为对应说明；正式要求以题干为准。')
x=XS[0];heading(x,92,CW,'① Authentication + Authorization')
note(x,124,CW,'login / identity / access；本例Actor为工作人员。')
names=['1 Actor','2 Identity Provider','3 Policy Decision','4 Policy Enforcement','5 Protected Service','6 Audit Trail']
ys=[153,188,223,258,293,338]
ns=[slim(x+16,y,190,n,'human' if i==0 else 'store' if i==5 else 'software',29 if i==5 else 23) for i,(y,n) in enumerate(zip(ys,names))]
for i,lab in enumerate(['identity request','identity + operation','permit / deny + scope','permitted request']):
 arrow([pt(ns[i],'B'),pt(ns[i+1],'T')],lab,(x+115,ys[i]+24),126)
arrow([pt(ns[3],'R'),(x+229,269.5),(x+229,352.5),pt(ns[5],'R')],'access result',(x+116,322),112)
t=roles(x,377,CW,[
 ('1 Actor','Requests a protected operation using an identifiable identity.','提出受保护操作。'),
 ('2 Identity Provider','Checks and confirms the identity of the requesting actor.','认证身份。'),
 ('3 Policy Decision','Decides whether the action and information scope are permitted.','裁决权限与范围。'),
 ('4 Policy Enforcement','Blocks denied requests and enforces the permitted information scope.','执行许可或拒绝。'),
 ('5 Protected Service','Accepts protected requests only through the enforced access path.','拒绝直达旁路。'),
 ('6 Audit Trail','Keeps a record of the access permission results.','记授权结果，不作裁决。')])

x=XS[1];heading(x,92,CW,'② Human Review Checkpoint')
note(x,124,CW,'human approval / review / uncertain case。')
ys=[153,194,235,286,337]
names=['1 Automation Boundary','2 Review Queue','3 Reviewer Workspace','4 Human Authority','5 Decision Recorder']
ns=[slim(x+16,y,210,n,'human' if i==3 else 'software',24) for i,(y,n) in enumerate(zip(ys,names))]
for i,lab in enumerate(['admissible item','case + evidence','information / action','human decision']):
 arrow([pt(ns[i],'B'),pt(ns[i+1],'T')],lab,(x+127,ys[i]+27),113,both=(i==2))
t=roles(x,377,CW,[
 ('1 Boundary','Checks whether automated output may enter the review path.','隔离自动输出与权威判断。'),
 ('2 Queue','Holds items that are waiting for a human judgement.','等待人工判断。'),
 ('3 Workspace','Shows review information and captures the human reviewer’s action.','展示材料，接收操作。'),
 ('4 Human Authority','Makes the human judgement required for this particular case.','指定人工最终判断。'),
 ('5 Recorder','Records and retains the human decision and required information.','记录后向获许可下游提供结果。')])
note(x,t,CW,'边界：自动输出不得绕过人，成为最终后果性动作。AI advice is not a human decision.')

x=XS[2];heading(x,92,CW,'③ Supervisor + Specialists')
note(x,124,CW,'分工分析；专员只能交限定结果，没有最终决定权。')
req=slim(x+43,153,157,'1 Request')
sup=slim(x+43,194,157,'2 Supervisor')
worker=slim(x+4,249,116,'3 Specialist Workers')
ctx=slim(x+137,249,102,'4 Shared Context')
val=slim(x+43,302,157,'5 Result Validator')
auth=slim(x+43,343,157,'6 Decision Authority')
arrow([pt(req,'B'),pt(sup,'T')],'bounded request',(x+128,179),111)
arrow([(x+75,218),(x+62,232),pt(worker,'T')],'tasks / results',(x+2,227),93,both=True)
arrow([pt(sup,'B'),pt(val,'T')],'results',(x+124,282),46)
arrow([pt(ctx,'R'),(x+242,261),(x+242,206),pt(sup,'R')],dash=True)
arrow([pt(ctx,'B'),(x+219,314),pt(val,'R')],dash=True)
arrow([pt(val,'B'),pt(auth,'T')],'validated output',(x+128,329),110)
t=roles(x,377,CW,[
 ('1 Request','Defines a limited analytical task for this case.','有边界的任务。'),
 ('2 Supervisor','Assigns tasks, collects specialist results and routes bounded output.','主管协调。'),
 ('3 Specialists','Returns bounded analysis, not the final authoritative decision.','如DiagnosisWorker与LimitEvidenceWorker。'),
 ('4 Shared Context','Supplies bounded case information for coordination and validation.','虚线＝本案上下文。'),
 ('5 Validator','Checks specialist results before they reach the decision authority.','校验后才能交最终决定者。'),
 ('6 Authority','Receives validated output and makes the final authoritative decision.','人工时可实例化为ClaimsReviewer。')])
finish('来源：review 第9-11张角色表及结构规则。必要角色均保留；线与短职责为教学整理，不是强制UML表示。')

# D3: compact combined architecture and a compact pipeline share a page.
start(3,'D3 组合与改图：权限控制＋人工审核；CI/CD检查门','上图是Section B教学组合，下图是Section C读图补练。图用短名；职责、边界和测试写在右列。')
x=XS[0];heading(x,92,SPAN,'组合H：工作台既要有待审案件，也要有获准工作人员')
note(x,124,SPAN,'本例只保护人审工作台的工作人员入口；其他敏感操作按题干另加保护。不是“所有理赔必须人审”。')
act=slim(x+5,158,124,'Reviewer','human')
idp=slim(x+185,158,124,'Staff Login')
pdp=slim(x+365,158,124,'Access Policy')
ai=slim(x+5,218,124,'AI Adviser')
aud=slim(x+185,218,124,'Access Audit Log','store',30)
pep=slim(x+365,218,124,'Access Gate')
gate=slim(x+5,283,124,'Review Admission Gate')
queue=slim(x+185,283,124,'Pending Claim Queue')
ws=slim(x+365,283,124,'Review Workspace')
store=slim(x+185,349,124,'Claim Decision Store','store',30)
human=slim(x+365,349,124,'Claims Reviewer','human')
arrow([pt(act,'R'),pt(idp,'L')],'request',(x+137,184),43)
arrow([pt(idp,'R'),pt(pdp,'L')],'identity +<br/>operation',(x+316,184),44)
arrow([pt(pdp,'B'),pt(pep,'T')],'permit / deny + scope',(x+432,188),73)
arrow([pt(pep,'L'),pt(aud,'R')],'access<br/>result',(x+316,246),44)
arrow([pt(ai,'B'),pt(gate,'T')],'evidence + advice',(x+72,252),98)
arrow([pt(pep,'B'),pt(ws,'T')],'permitted access',(x+432,253),73)
arrow([pt(gate,'R'),pt(queue,'L')],'admitted<br/>case',(x+137,310),43)
arrow([pt(queue,'R'),pt(ws,'L')],'case +<br/>evidence',(x+316,310),44)
arrow([pt(ws,'B'),pt(human,'T')],'information / action',(x+432,321),73,both=True)
arrow([pt(human,'L'),pt(store,'R')],'decision',(x+316,379),44)

heading(x,408,SPAN,'CI/CD补练：越权或检查失败，必须能挡住下一步')
names=['Agent Change','Permission Gate','Verification Gate','Human Review','Fix + Regression','Incident Report','Deploy','Release Gate']
ns=[]
for i,name in enumerate(names):
 row=0 if i<4 else 1;col=i%4
 ns.append(slim(x+2+col*132,451+row*51,108,name,'human' if i==3 else 'software',25))
for i in range(3):arrow([pt(ns[i],'R'),pt(ns[i+1],'L')])
arrow([pt(ns[3],'B'),pt(ns[7],'T')],'approval',(x+456,480),50)
for i in [7,6,5]:arrow([pt(ns[i],'L'),pt(ns[i-1],'R')])
note(x,537,SPAN,'下行从右向左：Release → Deploy → Incident → Fix。修复后返回Permission Gate，重新过权限、验证和批准；失败分支从略。')

x=XS[2];t=heading(x,92,CW,'组合图：职责与英文解释')
t=para(x,t,CW,'Staff Login认证身份；Access Policy决定许可与范围；Access Gate执行；Audit Log记授权结果。人审五角色对应D1/D2，AI仅给建议。',8.4,11.4)+7
t=para(x,t,CW,'The access gate blocks unauthorised access to the reviewer workspace.<br/><br/>AI advice cannot replace the human decision.<br/><br/>The decision store preserves the human decision and its evidence.',8.3,11.2)+7
t=heading(x,t,CW,'把图与需求、测试连起来')
t=para(x,t,CW,'SEC → 登录＋权限裁决＋执行门：无权限访问应被拒绝。<br/>HUM → 准入、队列、工作台、人工：没有人工决定不得提交最终结果。<br/>GOV → 决定与证据记录：检查能否关联到具体案件。',8.3,11.2)+8
t=heading(x,t,CW,'CI/CD：读图与改图短答')
t=para(x,t,CW,'Permission Gate checks changed files against the approved path policy.<br/>Verification Gate runs static checks and relevant regression tests.<br/>Release Gate checks approval and required evidence before release.',8.2,10.8)+7
t=para(x,t,CW,'The current path allows [action] without [check].<br/>Add [gate] before [sensitive action].<br/>Block the action when the check fails.<br/>Test this with [a rejected case].',8.2,10.8)+6
note(x,t,CW,'通用自查：Source从哪进入？Gate能否阻断？Sink是什么敏感动作？每条路径都过了要求的门吗？谁记录证据？失败去哪？')
finish('依据：review 第8-12张；QA p79-80、p87。两图均为教学设计，CI/CD未确认必须手画；正式六条治理约束以题干为准。')

# D4: course ADD patterns with compact diagrams and full short responsibilities below.
start(4,'D4 课内架构补练：守卫、证据与token成本','来自Quiz Reference的ADD讲评；不是新增三道已公布的期末必画题。图中短名与下方角色逐项对应。')
x=XS[0];heading(x,92,CW,'① Sanitize → Validate → Enforce')
note(x,124,CW,'不可信输入、AI建议、规则裁决；Quiz p35、p38。')
names=['1 Input Sanitizer','2 Interpreter','3 Output Validator','4 Rule Authority','5 Review Router','6 Security Log']
ys=[153,187,221,255,300,342]
ns=[slim(x+12,y,178,n,'store' if i==5 else 'software',29 if i==5 else 23) for i,(y,n) in enumerate(zip(ys,names))]
for i,lab in enumerate(['clean input','candidate evidence','valid evidence','needs judgement']):
 arrow([pt(ns[i],'B'),pt(ns[i+1],'T')],lab,(x+106,ys[i]+24),105)
arrow([pt(ns[2],'R'),(x+235,232.5),(x+235,311.5),pt(ns[4],'R')])
para(x+195,271,38,'invalid /<br/>uncertain',7,9)
arrow([pt(ns[0],'L'),(x+3,164.5),(x+3,356.5),pt(ns[5],'L')],dash=True)
for i in [2,3]:arrow([pt(ns[i],'L'),(x+3,ys[i]+11.5)],dash=True)
arrow([pt(ns[4],'B'),pt(ns[5],'T')],'event',(x+106,327),100,dash=True)
t=roles(x,381,CW,[
 ('1 Sanitizer','Cleans untrusted input before the model reads it.','先清理输入。'),
 ('2 Interpreter','Interprets documents and returns candidate evidence, not decisions.','概率解释不等于裁决。'),
 ('3 Validator','Checks model output before it affects any decision.','检查输出与证据。'),
 ('4 Rule Authority','Applies fixed rules using valid evidence and authoritative state.','有效案例可输出规则结果；按需补权威状态输入。'),
 ('5 Review Router','Routes invalid, uncertain or judgement-dependent cases to review.','不是所有案例必经人工。'),
 ('6 Security Log','Records security events without making the outcome decision.','虚线记安全事件。')])

x=XS[1];heading(x,92,CW,'② Audit Trail + Evidence')
note(x,124,CW,'决定可追溯、保留证据、防篡改；Quiz p36、p38。')
prod=slim(x+16,153,200,'1 Event Producer')
gate=slim(x+16,194,200,'2 Evidence Gateway')
store=slim(x+16,235,200,'3 Append-Only Store','store',29)
ret=slim(x+16,282,200,'4 Retention Policy')
reader=slim(x+16,316,200,'5 Audit Reader')
ver=slim(x+16,344,200,'6 Integrity Verifier')
arrow([pt(prod,'B'),pt(gate,'T')],'evidence event',(x+122,180),114)
arrow([pt(gate,'B'),pt(store,'T')],'admitted evidence',(x+122,221),114)
arrow([pt(store,'B'),pt(ret,'T')],'retained evidence',(x+122,267),114)
arrow([pt(store,'L'),(x+4,249.5),(x+4,328),pt(reader,'L')])
arrow([(x+4,328),(x+4,356),pt(ver,'L')])
t=roles(x,378,CW,[
 ('1 Producer','Produces events with decisions, evidence and version information.','在决定边界产生完整事件。'),
 ('2 Gateway','Admits valid evidence with the required source information.','含来源／派生标记与处理溯源。'),
 ('3 Store','Preserves accepted evidence without overwriting earlier records.','只追加保存。'),
 ('4 Retention','Applies the approved retention lifecycle to stored evidence.','生命周期政策独立管理。'),
 ('5 Audit Reader','Provides read-only access without changing the stored evidence.','只读访问，不修改证据。'),
 ('6 Verifier','Checks whether retained historical evidence has been altered.','后三者分别用存储，不是串行。')])

x=XS[2];heading(x,92,CW,'③ Token-Budget Router')
note(x,124,CW,'阈值、超限例外、实际用量；Quiz p37–38、p50。')
names=['1 Token Estimator','2 Budget Policy','3 Processing Router','4 Summarizer','5 Model Caller','6 Cost Monitor']
ys=[153,191,229,274,319,357]
ns=[slim(x+12,y,176,n, h=23) for y,n in zip(ys,names)]
for i,lab in enumerate(['estimate','permitted paths','reduce if needed','protected context','actual usage']):
 arrow([pt(ns[i],'B'),pt(ns[i+1],'T')],lab,(x+105,ys[i]+25),99)
arrow([pt(ns[2],'R'),(x+236,240.5),(x+236,330.5),pt(ns[4],'R')])
para(x+192,299,42,'direct<br/>if allowed',7,9)
arrow([pt(ns[0],'L'),(x+3,164.5),(x+3,368.5),pt(ns[5],'L')],dash=True)
arrow([pt(ns[1],'L'),(x+3,202.5)],dash=True)
t=roles(x,387,CW,[
 ('1 Estimator','Estimates token use before a processing path is selected.','调用前估算。'),
 ('2 Policy','Applies approved thresholds and the permitted exception rules.','包含平均预算与正常阈值。'),
 ('3 Router','Selects a processing path allowed by the budget policy.','路径选择独立于估算和调用。'),
 ('4 Summarizer','Reduces context while keeping all evidence needed for decisions.','必要证据不能删。'),
 ('5 Caller','Calls the model only through the approved processing path.','唯一受控调用入口。'),
 ('6 Monitor','Records actual token use and approved budget exceptions.','含批准、超限标记与实际用量；虚线为记录。')])
finish('来源：Quiz Reference p35-38、p48-50。角色与职责保留；短名、连线为教学整理，具体阈值和跨模式连接按题干。')

# D5: compact conceptual models, diagrams occupy only the space they need.
start(5,'D5 需求模型速查：目标、状态、数据与实体','RE p21介绍这些模型；Quiz p11、p28展示Goal Tree。未确认期末单独手画，不能替代Section B要求的架构H。')
x=XS[0];heading(x,92,CW,'① Goal Tree：为什么要做？')
note(x,124,CW,'goals / sub-goals / AND decomposition。')
root=slim(x+43,157,158,'Reliable Claim Handling')
l=slim(x+2,219,110,'Safe Decisions')
r=slim(x+130,219,112,'Traceable Decisions')
arrow([pt(root,'B'),(x+122,201),(x+57,201),pt(l,'T')])
arrow([(x+122,201),(x+186,201),pt(r,'T')])
para(x+129,184,60,'AND',8,10)
t=block(x,265,CW,'画法与含义',
 '① 顶层写整体目的。<br/>② 子目标描述要达到什么，不写软件组件名。<br/>③ AND＝所有子目标都满足；OR仅用于允许任一分支的题意。<br/><br/>'
 '本例：安全＝不得超限自动批准；可追溯＝保留决定及证据。两者都要。')
t=para(x,t,CW,'Both safety and traceability goals must be met.',8.5,11.3)+8
t=heading(x,t,CW,'易错：冲突不等于OR')
t=para(x,t,CW,'把两条互相冲突的需求画成OR，并没有取得stakeholder对取舍的同意；仍需协商优先级、权限与可接受条件。',8.5,11.3)+8
note(x,t,CW,'检查：每个子目标都能解释如何帮助父目标；按需标关联stakeholder。此处目标名为理赔教学改写。')

x=XS[1];heading(x,92,CW,'② State Machine：现在到哪一步？')
note(x,124,CW,'lifecycle / state / transition。状态不是组件。')
a=slim(x+48,157,148,'SUBMITTED')
b=slim(x+48,207,148,'CLAIM CHECK')
ap=slim(x+2,283,106,'APPROVED')
rv=slim(x+136,283,106,'REVIEW')
arrow([pt(a,'B'),pt(b,'T')],'start check',(x+128,186),110)
arrow([pt(b,'B'),(x+122,253),(x+55,253),pt(ap,'T')])
arrow([(x+122,253),(x+189,253),pt(rv,'T')])
para(x+2,257,48,'valid +<br/>within limit',7,9)
para(x+194,257,48,'over limit /<br/>uncertain',7,9)
t=block(x,328,CW,'画法与含义',
 '框内写申请的状态；线上写触发事件或条件。此图描述同一申请如何变化，不表示多个软件组件怎样分工。<br/><br/>'
 'An over-limit claim moves to review.<br/>超限申请转入人工审核。')
t=heading(x,t,CW,'按题干补，别靠猜')
t=para(x,t,CW,'本例按VHIS简化。拒绝、超时、重试等状态与条件，只有题意要求时补；不能默认所有理赔业务使用相同规则。',8.5,11.3)

x=XS[2];heading(x,92,CW,'③ Data Flow：传的是什么？')
a=slim(x+45,139,154,'Doctor Notes')
b=slim(x+45,187,154,'Sanitizer')
d=slim(x+45,235,154,'Interpreter')
arrow([pt(a,'B'),pt(b,'T')],'raw notes',(x+128,166),110)
arrow([pt(b,'B'),pt(d,'T')],'clean notes',(x+128,214),110)
note(x,273,CW,'线上写数据名。要完成决策链，接输出校验与规则执行（D4），不能让解释器自行裁决。')
heading(x,319,CW,'④ Domain Model：有哪些对象？')
a=slim(x+2,365,100,'Policyholder')
b=slim(x+144,365,98,'Claim')
c.setStrokeColor(colors.black);c.setLineWidth(.8);c.line(x+102,H-377,x+144,H-377)
para(x+105,361,10,'1',7,9);para(x+120,361,24,'1..*',7,9)
t=para(x,408,CW,'本例假设：一位投保人对应一到多份申请；每份申请属于一位投保人。数量写在对应端：投保人端1，申请端1..*。',8.4,11.3)+8
t=para(x,t,CW,'实体关系线不画处理箭头；关注对象、关系及数量，不能把数据库实体直接当作架构职责。',8.4,11.3)+8
note(x,t,CW,'四类图分别回答：目的是什么？状态如何变？数据怎样传？有哪些对象？先看题目问哪一个。')
finish('来源：RE PDF p21；Quiz Reference p11、p28。四图为教学简化，数量与业务条件以题干为准。')

c.save()
assert OUT.exists()
print(OUT)
print(f'Pages: {TOTAL_PAGES}. Compact A4 landscape; monochrome vector diagrams; role descriptions adjacent to diagrams.')
