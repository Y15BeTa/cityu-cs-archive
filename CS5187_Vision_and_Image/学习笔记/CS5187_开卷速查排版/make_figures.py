"""Rebuild the two vector teaching diagrams. Requires reportlab."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("FigureArial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
ROOT=Path(__file__).resolve().parent/'figures'
ROOT.mkdir(exist_ok=True)
BLUE=HexColor('#1B4F8A'); RED=HexColor('#B03A2E'); INK=HexColor('#1A2430'); PALE=HexColor('#EAF0F6')
def text(c,x,y,s,size=8,color=INK):
 c.setFillColor(color);c.setFont('FigureArial',size);c.drawString(x,y,s)
def line(c,x1,y1,x2,y2,color=BLUE,width=.8):
 c.setStrokeColor(color);c.setLineWidth(width);c.line(x1,y1,x2,y2)
def dot(c,x,y):c.setFillColor(INK);c.circle(x,y,2,fill=1,stroke=0)
c=canvas.Canvas(str(ROOT/'single_view.pdf'),pagesize=(250,122),initialFontName="FigureArial")
text(c,5,111,'Teaching diagram: frontoparallel special case',8,BLUE)
C=(24,63);T=(215,101);B=(215,27)
line(c,*C,*T);line(c,*C,*B);line(c,*B,*T,RED,2)
for p in [C,T,B]:dot(c,*p)
text(c,5,65,'C');text(c,218,96,'top');text(c,218,24,'base');text(c,221,61,'h',9,RED)
c.setDash(3,2);line(c,24,63,215,63);c.setDash()
line(c,24,13,215,13);line(c,24,10,24,16);line(c,215,10,215,16)
text(c,92,3,'known depth Z',8)
text(c,72,74,'same rays if Z and h scale together',7)
c.showPage();c.save()
c=canvas.Canvas(str(ROOT/'epipolar.pdf'),pagesize=(250,122),initialFontName="FigureArial")
text(c,5,111,'Teaching diagram: coplanar rays and baseline',8,BLUE)
p=c.beginPath();p.moveTo(22,22);p.lineTo(223,22);p.lineTo(134,99);p.close();c.setFillColor(PALE);c.drawPath(p,fill=1,stroke=0)
line(c,22,22,223,22,RED,1.1);line(c,22,22,134,99);line(c,223,22,134,99)
for x,y in [(22,22),(223,22),(134,99),(66.8,52.8),(187.4,52.8)]:dot(c,x,y)
text(c,8,9,'C1');text(c,221,9,'C2');text(c,136,99,'X');text(c,57,57,'x');text(c,190,57,"x'")
text(c,92,39,'epipolar plane',8);text(c,100,9,'baseline',8,RED)
c.showPage();c.save()
print('Two vector diagrams generated')
