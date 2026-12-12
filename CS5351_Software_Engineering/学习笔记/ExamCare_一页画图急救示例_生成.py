from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math
import tempfile
ROOT=Path(__file__).resolve().parents[1]
for name,weight in [('HL','Light'),('HM','Medium')]:
 pdfmetrics.registerFont(TTFont(name,str(Path(tempfile.gettempdir()) / f'CS5351-supp-Heiti-{weight}.ttf')))
OUT=ROOT/'开卷材料'/'CS5351_ExamCare_一页画图急救示例_黑白.pdf'
W,H=landscape(A4)
c=canvas.Canvas(str(OUT),pagesize=(W,H));c.setTitle('ExamCare：按预印格式画认证授权＋人审（教学示例）')
def text(x,t,w,s,size=8.5,bold=False):
 p=Paragraph(s,ParagraphStyle('p',fontName='HM' if bold else 'HL',fontSize=size,leading=size*1.25,textColor='#000000'))
 _,h=p.wrap(w,800);p.drawOn(c,x,H-t-h);return t+h

def box(x,t,w,h,s,kind='component'):
 c.setStrokeGray(0);c.setFillGray(1);c.setLineWidth(.9)
 c.roundRect(x,H-t-h,w,h,4,stroke=1,fill=1)
 if kind=='state':c.roundRect(x+2,H-t-h+2,w-4,h-4,3,stroke=1,fill=0)
 p=Paragraph(s,ParagraphStyle('b',fontName='HM',fontSize=8.2,leading=10,alignment=1,textColor='#000000'))
 _,ph=p.wrap(w-8,200);p.drawOn(c,x+4,H-t-(h+ph)/2)
 return {'L':(x,t+h/2),'R':(x+w,t+h/2),'T':(x+w/2,t),'B':(x+w/2,t+h)}

def edge(points,both=False,dash=False):
 c.setLineWidth(.9);c.setStrokeGray(0);c.setFillGray(0);c.setDash(3,2) if dash else c.setDash()
 p=c.beginPath();p.moveTo(points[0][0],H-points[0][1])
 for x,y in points[1:]:p.lineTo(x,H-y)
 c.drawPath(p);c.setDash()
 def head(a,b):
  a0=math.atan2(b[1]-a[1],b[0]-a[0]);q=c.beginPath();q.moveTo(b[0],H-b[1])
  for d in [-.5,.5]:q.lineTo(b[0]-5*math.cos(a0+d),H-(b[1]-5*math.sin(a0+d)))
  q.close();c.drawPath(q,stroke=0,fill=1)
 head(points[-2],points[-1])
 if both:head(points[1],points[0])

def actor(x,t,label,w=100):
 c.setFillGray(0);c.circle(x+10,H-t-6,4,fill=1,stroke=0)
 c.setLineWidth(1.1);c.line(x+10,H-t-10,x+10,H-t-22);c.line(x+2,H-t-15,x+18,H-t-15)
 c.line(x+10,H-t-22,x+3,H-t-29);c.line(x+10,H-t-22,x+17,H-t-29)
 text(x+25,t,w-25,label,8.5,True)

text(14,12,W-28,'CS5351 · 1页画图急救 · 黑白打印 · 2026-12-08',8)
text(14,29,W-28,'沿用预印图：先补权限裁决，再补人工审核路径',15,True)
text(14,52,W-28,'教学假设：题目要求认证授权＋人工审核，只有指定人工可作最终决定。此图不是已公布的完整H；正式题若指定其他模式、角色或约束，必须相应补入。',8.5)
actor(32,83,'SDS Officer<br/>requester',125)
sso=box(185,84,160,34,'SSO / Identity Provider<br/>(external service)')
ai=box(680,93,145,40,'University Private LLM<br/>(external service)')
edge([(143,100),(185,100)]);text(147,85,39,'login',7)
c.setLineWidth(1);c.setStrokeGray(0);c.roundRect(25,H-373,638,223,7,fill=0,stroke=1)
text(265,153,170,'ExamCare system boundary',7.5,True)
gw=box(35,183,130,40,'H1 Access Gateway<br/>(Policy Enforcement)')
pol=box(200,183,140,40,'H2 Access Policy<br/>(Policy Decision)')
gate=box(380,183,130,40,'H3 Review Gate<br/>(Automation Boundary)')
queue=box(540,183,110,40,'H4 Review Queue')
ws=box(540,281,110,40,'H5 Review Workspace')
rec=box(365,281,130,40,'H6 Decision Recorder')
state=box(200,281,130,40,'H7 Decision Evidence<br/>(state / evidence)',kind='state')
audit=box(200,335,130,27,'H8 Access Audit',kind='state')
edge([(45,113),(45,183)]);text(49,125,105,'request + operation',7)
edge([(265,118),(265,136),(100,136),(100,183)]);text(105,139,130,'identity token',7)
edge([gw['R'],pol['L']],both=True);text(168,166,171,'identity + action / permit or deny',6.8)
edge([gw['B'],(100,246),(445,246),gate['B']]);text(214,232,185,'permitted case + evidence',7.1)
edge([gate['R'],queue['L']]);text(511,169,135,'admitted case',7)
edge([queue['B'],ws['T']]);text(599,245,58,'case +<br/>evidence',7)
edge([ai['B'],(752.5,167),(445,167),gate['T']]);text(535,140,210,'AI advice + evidence only',7.1)
edge([ws['L'],rec['R']]);text(387,264,174,'human decision + evidence',7)
edge([rec['L'],state['R']]);text(331,304,35,'record',6.6)
actor(689,286,'Authorised Reviewer<br/>(role from the case)',133)
edge([(689,318),(677,318),(677,395),(15,395),(15,203),gw['L']])
text(265,382,360,'reviewer access request → H1 (must be authorised)',7.4)
edge([gw['B'],(100,367),(595,367),ws['B']]);text(340,353,290,'authorised review access / reviewer action',7.1)
edge([gw['R'],(177,203),(177,348),audit['L']]);text(181,322,150,'authorization outcome',6.8)
text(679,338,150,'ARRO / ETS：仅在题目要求时，连接相应获准的下游流程。',7.5)

c.setFillGray(.9);c.rect(14,H-438,W-28,21,fill=1,stroke=0)
text(20,421,W-40,'照着落笔：框名与编号可改，职责和强制路径必须保留',9.5,True)
text(14,444,400,'① 保留纸上的SSO、H1、边界及外部系统；H1是执行门，另补H2判断权限，H8记录授权结果。<br/>② H3→H4→H5：收进人审、排队、显示材料。人工通过H1访问工作台。<br/>③ 工作台捕获人工决定→H6记录→H7留证；等待或超时都不等于批准。',8.4)
text(431,444,397,'④ LLM只给advice + evidence，不能直接批准或写成最终决定。<br/>⑤ 箭头旁写交接内容；按纸上图例区分组件、证据、外部系统和人。<br/>⑥ 右侧红色空框用途照片未标明，按试卷说明使用；不得自行猜测。',8.4)
text(14,507,W-28,'图后可写：Every protected operation must pass through the Access Gateway. The AI gives advice, but the authorised human makes the final decision.',9.2,True)
text(14,541,W-28,'检查：有无绕过H1的敏感入口？有无AI直接作最终决定？是否保留人审五角色？若还要求Supervisor + Specialists，另补主管、专员、共享上下文、验证器与最终权威。',8)
c.setLineWidth(.5);c.line(14,23,W-14,23)
text(14,575,W-65,'依据：用户提供的预印答图纸＋review三模式；额外流程为教学假设。原四面补充材料保持不变。',6.5)
c.setFillGray(0);c.setFont('HL',7);c.drawRightString(W-14,10,'1 / 1')
c.save();print(OUT)
