"""Compact supplement to the frozen handouts; official roles vs teaching examples.

Run with bundled Python and PYTHONPATH=/tmp/cs5351-examcare-libs.
Sources: cs5351-review.pptx slides 4, 6, 8-12 (local 2026-11-20 version).
"""
from pathlib import Path
import math
import re
import tempfile
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont as FontToolsFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '开卷材料' / 'CS5351_ExamCare与复习课补充.pdf'
for weight, name in [('Light', 'HL'), ('Medium', 'HM')]:
    fp = Path(tempfile.gettempdir()) / f'CS5351-supp-Heiti-{weight}.ttf'
    FontToolsFont(f'/System/Library/Fonts/STHeiti {weight}.ttc', fontNumber=1).save(fp)
    pdfmetrics.registerFont(TTFont(name, str(fp)))

W, H = landscape(A4)
LEFT, RIGHT, GAP = 37, 23, 17
CW = (W-LEFT-RIGHT-2*GAP)/3
XS = [LEFT+i*(CW+GAP) for i in range(3)]
BLUE, INK, GREY, RED = map(colors.HexColor, ['#1B4F8A','#1A2430','#5D6B79','#B03A2E'])
PALE, LINE, BAR = map(colors.HexColor, ['#F2F7FC','#C9D7E5','#DCE9F7'])
c = canvas.Canvas(str(OUT), pagesize=(W,H), pageCompression=1)
c.setTitle('CS5351 ExamCare与复习课补充：原文角色与手画示例')
c.setAuthor('CS5351 revision notes')
page = 0
locations = []

def para(x, t, w, text, size=8.3, lead=10.7, color=INK, bold=False, align=0, limit=555):
    style = ParagraphStyle('p', fontName='HM' if bold else 'HL', fontSize=size,
                           leading=lead, textColor=color, alignment=align, wordWrap='LTR')
    p = Paragraph(text, style)
    _, h = p.wrap(w, 1200)
    assert t+h <= limit, (page, t, h, text[:80])
    p.drawOn(c, x, H-t-h)
    locations.append((page,x,t,w,h,re.sub('<[^>]*>','',text)))
    return t+h

def title(x,t,text,w=CW):
    c.setFillColor(BAR); c.rect(x,H-t-23,w,23,fill=1,stroke=0)
    para(x+6,t+5,w-12,text,9.5,12,BLUE,True)
    return t+29

def note(x,t,text,w=CW):
    return para(x,t,w,text,7.5,9.5,GREY)+4

def key(x,t,text):
    return para(x,t,CW,text,7.5,9.5,INK)+4

def role(x,t,n,en,zh,res,interaction):
    t=para(x,t,CW,f'{n} {en}',8.6,10.6,BLUE,True)
    t=para(x,t,CW,zh,7.5,9.2,GREY)
    t=para(x,t,CW,escape(res)+'<br/>'+escape(interaction),8.0,10.1)+5
    c.setStrokeColor(LINE);c.setLineWidth(.45);c.line(x,H-t+2,x+CW,H-t+2)
    return t+2

def start(n,title_text,sub):
    global page
    page=n
    para(LEFT,29,W-LEFT-RIGHT,'CS5351 · ExamCare与复习课补充',7.5,10,BLUE)
    c.setFont('HL',7.5);c.setFillColor(GREY);c.drawRightString(W-RIGHT,H-37,'2026-12-08 · 横三栏 · 独立补充页')
    para(LEFT,46,W-LEFT-RIGHT,title_text,14,17,BLUE,True)
    para(LEFT,67,W-LEFT-RIGHT,sub,8.0,10,GREY)

def finish(source):
    c.setStrokeColor(LINE);c.setLineWidth(.45);c.line(LEFT,29,W-RIGHT,29)
    para(LEFT,570,W-LEFT-RIGHT,source,6.8,8.5,GREY,limit=582)
    c.setFont('HL',7.1);c.setFillColor(GREY);c.drawCentredString(W/2,6,f'S{page} / S3')
    c.showPage()

AUTH=[
('Actor','请求者','Requests a protected operation.','Sends a request under an identifiable identity.'),
('Identity Provider','身份提供者：认证是谁','Authenticates the Actor.','Supplies authenticated identity.'),
('Policy Decision','权限裁决：能做什么','Decides whether the action and information scope are permitted.','Returns permit/deny and permitted scope.'),
('Policy Enforcement','权限执行：真正拦住','Enforces the decision before access or action.','Blocks requests not permitted.'),
('Protected Service','受保护的业务服务','Performs the protected operation only through the enforced path.','Must not accept a bypass.'),
('Audit Trail','授权结果记录','Remembers authorization outcomes.','Receives authorization-result information.'),
]
HUMAN=[
('Automation Boundary','自动化边界／人审准入','Separates automated output from authoritative judgement; checks admission to review.','Sends an admissible item to the Review Queue.'),
('Review Queue','待人工审核队列','Holds an item awaiting human judgement.','Releases it to the Reviewer Workspace.'),
('Reviewer Workspace','审核工作台','Presents review information and captures reviewer action.','Exchanges information/action with Human Authority.'),
('Human Authority','题目指定的人工判断者','Makes the designated human judgement.','Sends the final decision to Decision Recorder.'),
('Decision Recorder','决定记录器','Records and retains the human decision and required information.','Exposes the recorded result to permitted downstream processing.'),
]
SPECIAL=[
('Request','有明确边界的工作请求','Defines bounded work.','Input to the Supervisor.'),
('Supervisor','主管：协调、分发、收集','Coordinates specialist work and routes bounded result.','Dispatches tasks and collects results.'),
('Specialist Worker(s)','专员：只做限定的分析','Performs one bounded analytical responsibility.','Returns a bounded result, not unrestricted action.'),
('Shared Context','限于本案的共享信息','Remembers bounded information for the case.','Supplies context to coordination and validation.'),
('Result Validator','结果验证器','Checks specialist results before final authority.','Produces validated output.'),
('Decision Authority','最终决定权威','Makes the final authoritative decision.','Receives validated output; specialists cannot substitute for this role.'),
]

start(1,'S1 老师公开了什么？案例原文＋三种模式的角色表',
      '取代另印PPT第4、9-11张；英文职责与交互按原文保留，中文为阅读提示。阅卷中的具体职责与约束以试卷为准。')
t=85
t=para(LEFT,t,W-LEFT-RIGHT,
       '<font name="HM" color="#1B4F8A">ExamCare · 官方公开首句</font>  '
       'Kowloon University provides special examination arrangements for students with verified health-related needs '
       'without changing what an examination assesses.',8.8,11.3)
t=para(LEFT,t+3,W-LEFT-RIGHT,
       '<font name="HM">中文：</font>大学为有已核验健康相关需要的学生提供特殊考试安排，但不得改变考试所考查的内容。'
       'verified＝已核验；arrangement＝安排；assesses＝考查。',8.1,10.5)
t=para(LEFT,t+3,W-LEFT-RIGHT,
       '<font name="HM">角色／人名：</font>SDS 学生发展服务（Grace Ho、Leo Chan）；ARRO 学术规章与记录（Winnie Lau）；'
       'Academic Department 学系（Martin Yeung）；Students 学生（Chloe Ng）；CSC 计算机服务（Ken Wong）；'
       'Quality Assurance and Audit 质量与审计（Irene Tse）。',7.8,10)
t=para(LEFT,t+3,W-LEFT-RIGHT,
       '<font color="#B03A2E">公开职责有省略号：</font>不能预定批准人、期限、完整G/H或六条治理约束；S2为教学实例，不是已公布试题答案。',7.8,10)
TOP=t+8
assert TOP<192,TOP
for x,name,rows,rule,task in [
 (XS[0],'① Authentication + Authorization',AUTH,
  'No direct bypass to the Protected Service.<br/>受保护服务不得被直接绕过权限执行点访问。',
  'RE 35：校验与补全15；冲突协商15；等价声明5。五类缺陷、缺失需求／不变式及fit criteria。查知识A2-A6。'),
 (XS[1],'② Human Review Checkpoint',HUMAN,
  'Automated output cannot bypass Human Authority and become the consequential final action.<br/>自动输出不得绕过人工成为最终后果性动作。',
  'SA 45：按指定模式画H并解释22；责任映射、G/H评价、supports X及artifacts共23。查知识B1-B8。'),
 (XS[2],'③ Supervisor + Specialists',SPECIAL,
  'Specialists return bounded results and do not acquire final decision authority.<br/>专员只返回限定结果，不取得最终决定权。',
  'QA 20：按题给六约束分析CI/CD、事故与提案；降低审查负担并保留必需控制。查知识C7-C8。'),
]:
    y=title(x,TOP,name)
    for i,row in enumerate(rows,1): y=role(x,y,i,*row)
    y=para(x,y+2,CW,'<font name="HM" color="#B03A2E">结构规则</font><br/>'+rule,7.8,10.1)+6
    y=para(x,y,CW,task,7.6,9.6)
    print('S1 column bottom',name,round(y,1))
finish('来源：cs5351-review.pptx 第4、6、8-12张；原课件模式表为角色／职责／交互。原知识册与画图册页码保持不变。')

# Compact diagrams: maximum graphic height 104pt (<38 mm); role numbers stay
# visible in black-and-white. Interaction labels are keyed immediately below.
def node(x,t,w,h,text,kind='box'):
    c.setStrokeColor(colors.black);c.setFillColor(colors.white);c.setLineWidth(.7)
    if kind=='human':c.ellipse(x,H-t-h,x+w,H-t,stroke=1,fill=1)
    elif kind=='store':
        c.rect(x,H-t-h+3,w,h-6,fill=1,stroke=0)
        c.line(x,H-t-3,x,H-t-h+3);c.line(x+w,H-t-3,x+w,H-t-h+3)
        c.ellipse(x,H-t-6,x+w,H-t,fill=1,stroke=1)
        p=c.beginPath();p.moveTo(x,H-t-h+3);p.curveTo(x,H-t-h-1,x+w,H-t-h-1,x+w,H-t-h+3);c.drawPath(p)
    else:c.rect(x,H-t-h,w,h,stroke=1,fill=1)
    width=w-6 if kind!='human' else w*.82
    style=ParagraphStyle('node',fontName='HM',fontSize=7.6,leading=9.2,alignment=1,textColor=colors.black)
    p=Paragraph(text,style);_,ph=p.wrap(width,100)
    assert ph<h-4,(text,ph,h)
    text_top=t+(h-ph)/2 if kind!='store' else t+7+(h-7-ph)/2
    p.drawOn(c,x+(w-width)/2,H-text_top-ph)
    return {'T':(x+w/2,t),'B':(x+w/2,t+h),'L':(x,t+h/2),'R':(x+w,t+h/2)}

def edge(points,both=False,dash=False):
    c.setStrokeColor(colors.black);c.setFillColor(colors.black);c.setLineWidth(.75)
    c.setDash(2,2) if dash else c.setDash()
    p=c.beginPath();p.moveTo(points[0][0],H-points[0][1])
    for x,t in points[1:]:p.lineTo(x,H-t)
    c.drawPath(p);c.setDash()
    def head(a,b):
        angle=math.atan2(b[1]-a[1],b[0]-a[0]);p=c.beginPath();p.moveTo(b[0],H-b[1])
        for off in [-.45,.45]:p.lineTo(b[0]-4*math.cos(angle+off),H-(b[1]-4*math.sin(angle+off)))
        p.close();c.drawPath(p,stroke=0,fill=1)
    head(points[-2],points[-1])
    if both:head(points[1],points[0])

def mapping(x,t,items):
    for name,meaning in items:
        t=para(x,t,CW,f'<font name="HM">{name}</font>  {meaning}',8.0,10.6)+3
    return t

start(2,'S2 ExamCare手画示例：按题目选模式，再替换名字与权限',
      '教学实例，依据PPT第9-11张；图例：矩形＝软件，椭圆＝人工，圆柱＝实际存储；形状约定不是强制UML。箭头含义紧跟图下。')
para(LEFT,85,W-LEFT-RIGHT,
     '<font name="HM">适用前提：</font>下列分别演示“受保护操作”“指定人工审核路径”“限定分析任务”。'
     '批准人写Authorised Reviewer／Decision Authority，按试卷替换；不假定SDS或ARRO拥有最终批准权。',8.2,10.8)
para(LEFT,111,W-LEFT-RIGHT,
     '<font color="#B03A2E">考场先查：</font>题目要求哪几个模式？哪些动作必须人工？图中不得出现旁路。'
     '三张图是可组合的局部模板，不代表完整ExamCare；“不得改变考试考查内容”的执行与验证仍须按题意落实。',7.8,10.2)

for x,heading in zip(XS,['① 认证授权：谁可以访问或操作？','② 人工审核：谁作最终判断？','③ 主管专员：谁分析，谁拍板？']):title(x,142,heading)
bx=[x+4 for x in XS]
NW=70;NH=27;Y1=180;Y2=244;DX=81

# Authentication: policy enforcement controls the service; audit is a side path.
x=XS[0]+4
a=node(x,Y1,NW,NH,'1 Staff',kind='human')
b=node(x+DX,Y1,NW,NH,'2 Campus<br/>Login')
d=node(x+DX*2,Y1,NW,NH,'3 Access<br/>Policy')
e=node(x+DX*2,Y2,NW,NH,'4 Access<br/>Gate')
f=node(x+DX,Y2,NW,NH,'5 ExamCare<br/>Service')
g=node(x,Y2,NW,NH,'6 Access<br/>Audit',kind='store')
edge([a['R'],b['L']]);edge([b['R'],d['L']]);edge([d['B'],e['T']]);edge([e['L'],f['R']])
edge([e['B'],(e['B'][0],281),(g['B'][0],281),g['B']],dash=True)
t=key(XS[0],288,'1→2 身份请求；2→3 identity + operation')
t=key(XS[0],t,'3→4 permit / deny + scope')
t=key(XS[0],t,'4→5 permitted request；4→6 授权结果（虚线）')
t=mapping(XS[0],t,[
 ('1 Staff','发起访问或操作，权限按题干。'),
 ('2 Campus Login','对应Identity Provider，核验身份。'),
 ('3 Access Policy','对应Policy Decision，判许可与范围。'),
 ('4 Access Gate','对应Policy Enforcement，拦截拒绝项。'),
 ('5 ExamCare Service','只接受经过权限门的请求。'),
 ('6 Access Audit','保存授权结果，不作业务决定。'),
])
t=title(XS[0],t+3,'图后英文解释：可按题干改写')
t=para(XS[0],t,CW,'Campus Login checks the staff identity.<br/>Access Policy decides the permitted action and scope.<br/>Access Gate blocks denied requests.<br/>ExamCare Service must not accept a bypass.',8.3,11.2)+7
t=para(XS[0],t,CW,'<font name="HM">检查：</font>登录不等于有权批准；所有相关入口都要受控。若题目指定人审，再把服务连接到中栏人审路径。',8.0,10.6)

# Human review: five required roles plus an upstream AI adviser.
x=XS[1]+4
a=node(x,Y1,NW,NH,'A AI<br/>Adviser')
b=node(x+DX,Y1,NW,NH,'1 Review<br/>Gate')
d=node(x+DX*2,Y1,NW,NH,'2 Review<br/>Queue')
e=node(x+DX*2,Y2,NW,NH,'3 Review<br/>Workspace')
f=node(x+DX,Y2,NW,NH,'4 Authorised<br/>Reviewer',kind='human')
g=node(x,Y2,NW,NH,'5 Decision<br/>Store',kind='store')
edge([a['R'],b['L']]);edge([b['R'],d['L']]);edge([d['B'],e['T']]);edge([e['L'],f['R']],both=True);edge([f['L'],g['R']])
t=key(XS[1],288,'A→1 advice + evidence；1→2 admitted item')
t=key(XS[1],t,'2→3 case + evidence；3↔4 information / action')
t=key(XS[1],t,'4→5 human decision；5仅向获准下游提供记录')
t=mapping(XS[1],t,[
 ('A AI Adviser','可准备证据与建议，不是最终批准人。'),
 ('1 Review Gate','Automation Boundary：检查人审准入。'),
 ('2 Review Queue','暂存等待人工判断的申请。'),
 ('3 Review Workspace','展示材料并接收人的操作。'),
 ('4 Authorised Reviewer','Human Authority：作指定判断。'),
 ('5 Decision Store','Decision Recorder：保存决定与证据。'),
])
t=title(XS[1],t+3,'图后英文解释：可按题干改写')
t=para(XS[1],t,CW,'The AI gives advice and evidence.<br/>The queue holds requests waiting for review.<br/>The authorised reviewer makes the human decision.<br/>The store records the decision and required evidence.',8.3,11.2)+7
t=para(XS[1],t,CW,'<font name="HM">检查：</font>未取得指定人工决定，自动结果不能直接成为最终动作；等待或超时不等于批准。人审准入门不等于权限门。',8.0,10.6)

# Specialists: task/results round-trip; shared context feeds both coordinator and validator.
x=XS[2]+4
a=node(x,Y1,NW,NH,'1 Bounded<br/>Request')
b=node(x+DX,Y1,NW,NH,'2 Case<br/>Supervisor')
d=node(x+DX*2,Y1,NW,NH,'3 Specialist<br/>Workers')
e=node(x+DX*2,Y2,NW,NH,'4 Shared<br/>Context')
f=node(x+DX,Y2,NW,NH,'5 Result<br/>Validator')
g=node(x,Y2,NW,NH,'6 Decision<br/>Authority')
edge([a['R'],b['L']]);edge([b['R'],d['L']],both=True);edge([b['B'],f['T']]);edge([e['L'],f['R']],dash=True);edge([f['L'],g['R']])
edge([e['T'],(e['T'][0],237),(b['R'][0]+4,237),(b['R'][0]+4,216),(b['B'][0]+18,216),(b['B'][0]+18,b['B'][1])],dash=True)
t=key(XS[2],288,'1→2 task；2↔3 bounded task / result')
t=key(XS[2],t,'2→5 collected results；4→2、5 scoped context')
t=key(XS[2],t,'5→6 validated output；专员不得直接执行最终动作')
t=mapping(XS[2],t,[
 ('1 Bounded Request','限定本次要分析的申请与问题。'),
 ('2 Case Supervisor','协调专员、收集并路由分析结果。'),
 ('3 Specialist Workers','例：材料核验／安排建议；仅分析。'),
 ('4 Shared Context','本案证据与版本，按权限供给信息。'),
 ('5 Result Validator','检查输出合约、来源与一致性。'),
 ('6 Decision Authority','按题干指定最终权威；未预定部门。'),
])
t=title(XS[2],t+3,'图后英文解释：可按题干改写')
t=para(XS[2],t,CW,'The supervisor assigns bounded tasks.<br/>Specialists return evidence and analysis.<br/>The validator checks the collected results.<br/>Only the designated authority makes the final decision.',8.3,11.2)+7
t=para(XS[2],t,CW,'<font name="HM">检查：</font>共享信息必须有范围；专员不得绕过验证和权威。若题目要求人工，6可接入中栏人审模式，不把专员直接连到最终执行。',8.0,10.6)
para(LEFT,537,W-LEFT-RIGHT,'<font name="HM">组合提示：</font>若题目要求认证＋人审，可让受保护服务承接工作台入口；待审申请仍从队列送入工作台。若还指定其他敏感操作，也要保护其入口。',7.6,10)
finish('教学图据review第9-11张实例化；查旧册：知识B3-B6（p9-11），画图D1-D3，习题Q14-Q16（正文p4-5）。Q10批准权按试卷核对。')

def qa(x,t,no,name,q,zh,answer,why):
    t=title(x,t,f'{no} {name}')
    t=para(x,t,CW,'<font name="HM">Q.</font> '+q,8.2,10.7)+4
    t=note(x,t,zh)
    t=para(x,t,CW,'<font name="HM">A.</font> '+answer,8.3,11.0)+5
    t=para(x,t,CW,'<font name="HM">答题要领：</font>'+why,7.9,10.3)+9
    return t

start(3,'S3 ExamCare练习与短答：先判问题，再写依据、措施与验证',
      '以下均为依据公开任务自编的教学题与参考答法，不是老师真题或标准答案；本页新增流程、冲突及事故均为明确假设。')
para(LEFT,85,W-LEFT-RIGHT,
     '<font name="HM">共同已知：</font>特殊考试安排服务于已核验健康相关需要，且不得改变考试考查内容。'
     '<font color="#B03A2E">题设未给的部门权限、时限和数字不要补成事实。</font>读题先替换本页假设，再使用参考句。',8.0,10.5)

x=XS[0];t=119
t=qa(x,t,'E1','RE：含糊需求怎样改？',
     'Review: “ExamCare should process requests quickly.” What is missing?',
     '只给出“快速处理”，没有具体时间标准。',
     '“Quickly” has no measurable acceptance condition. Clarify the start event, end event, time bound and workload with the requirement owner. Test response time under those agreed conditions.',
     '先写vague，再找可观察判据；不能自己编2天或500ms。时间界限未确认时明确留作待协商。查A2-A3、A7。')
t=qa(x,t,'E2','RE：不变式＋验收判据',
     'An arrangement changes what the exam assesses, but a reviewer has approved it. Is it acceptable?',
     '教学假设：某安排改变了考查内容，但已有人工批准。',
     'No. Human approval does not remove the stated constraint. No arrangement may change what the examination assesses. Submit a known violating arrangement and verify that activation is blocked, even when approval is present.',
     '不变量与可执行测试一起写。测试样例须有可信判断依据；系统或专家怎样判断改变考查内容，仍需明确。查A1、A3。')
t=title(x,t,'E3 RE：等价反例（短题）')
t=para(x,t,CW,'<font name="HM">Q.</font> Are “must not auto-approve” and “must reject” equivalent?<br/><br/>'
       '<font name="HM">A.</font> No. A request may be sent to a human reviewer without being automatically approved. The first rule permits this; the second requires rejection.',8.2,10.8)+5
para(x,t,CW,'中文：转人工的申请满足“不自动批准”，却不满足“必须拒绝”；一个反例即可否定等价。查A6。',7.9,10.3)

x=XS[1];t=119
t=qa(x,t,'E4','RE：冲突、权限与两个方案',
     'Assume every case needs complete review, but some complete reviews exceed a fixed resource cap. Partial review and unreviewed release are prohibited. How should the conflict be resolved?',
     '教学假设：完整审核会超资源上限；又不准部分审核或未审先发布。资源指什么以题设为准。',
     'The obligations cannot all hold under this baseline. Option A allows an approved cap exception and keeps full review, with higher resource cost. Option B keeps the cap and holds infeasible cases for a separately authorised review route, with delay and extra human work. Confirm feasibility and approval with the relevant owners.',
     '方案B只有在完整审核和替代路径可获授权、确实可行时成立；否则仍未解冲突。用有权人参与的workshop确认优先级，不能擅自改上限。查A4-A5。')
t=qa(x,t,'E5','SA：画H、映射与评价',
     'Assume human review is required. G writes AI advice as the final decision when the reviewer times out. Propose H and justify one responsibility mapping.',
     '教学假设：指定人审；G却在超时后把AI建议变成最终决定。',
     'G violates the human-review boundary. Use S2’s review gate, queue, workspace, authorised reviewer and decision store. The queue preserves pending cases; the reviewer makes the decision. On timeout, keep the case pending or use an authorised escalation. Test a timeout without human approval and check that no final action occurs.',
     '写图＋说明。可映射：人审义务→获得有效人工决定→B4→Human Authority→Authorised Reviewer。G缺有效边界；H仍须验证所有相关路径。查B2、B4、B7。')

x=XS[2];t=119
t=qa(x,t,'E6','QA：流水线绿了就能发布吗？',
     'Assume release requires independent review and trusted tests. An agent deletes a failing test and labels its own change “reviewed”. CI is green. Assess the release.',
     '教学假设：必须独立审查并保留可信测试；Agent删了失败测试后自称已审。',
     'The release violates both constraints. Restore the trusted test and require independent review of test and pipeline changes. Block release until all required checks and approval pass. Test deletion and missing approval must both prevent release.',
     '约束→违规证据→执行门→验证。删测试或改期望必须有获授权的需求变更依据；不能只补一句Prompt。查C4、C7-C8。')
t=qa(x,t,'E7','QA：评估“换更强模型”提案',
     'After an unauthorised final action, the team proposes replacing the model with a stronger one. Is this sufficient?',
     '教学假设：出现越权最终动作，提案只更换模型。',
     'No. A stronger model does not enforce authority. Repair the bypass and required gate; retain decision evidence. Replace the model with an always-approve adversary and verify that unauthorised actions are blocked. Replay the incident and run regression tests.',
     '升级模型可改善部分输出，但不能据此证明权限已守住。局限：验证器、权限配置和下游入口本身仍可能有缺陷。查C3、C6、C8。')
t=title(x,t,'E8 SA：artifact怎样写才有内容？')
t=para(x,t,CW,'<font name="HM">Q.</font> Name one artifact for checking authority.<br/>'
       '<font name="HM">A.</font> Provide a responsibility map linking each decision obligation to its component, authorised role, interface and verification test.',8.2,10.8)+5
para(x,t,CW,'中文：名称后写具体字段和用途；可再给权限表、ADR或trace matrix，但按小问挑选。查B8。旧题入口：Q10/11、Q14-16、Q19/20。',7.9,10.3)
finish('题型依据：review第6、8、12张；所有题答为教学改编。先用题干事实作判断，再换组件名、权限、条件与验证。旧册无须重排。')
c.save()
assert max(p for p,*_ in locations)==3
print('OUTPUT',OUT)
print('TEXT_BLOCKS',len(locations))
