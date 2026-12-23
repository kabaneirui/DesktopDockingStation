from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor as color
from reportlab.lib.pagesizes import A4,landscape
from pathlib import Path
from math import tan,radians
P=Path(__file__).parent
c=canvas.Canvas(str(P/'check/Desk-1to1-A4.pdf'),pagesize=landscape(A4));c.setTitle('D18 / B  |  900 x 300 mm  |  1:1  |  A4 landscape')
ink='#243E4A';red='#AD3825';teal='#096A64';brown='#A3600E';pale='#DDF2ED'
def line(x,y,w,h,cl=ink,wt=.25):
 c.setLineWidth(wt);c.setStrokeColor(color(cl));c.line(x,y,w,h)
def box(x,y,w,h,bg,cl=ink):
 c.setStrokeColor(color(cl));c.setLineWidth(.28);c.setFillColor(color(bg));c.rect(x,y,w,h,fill=1,stroke=1)
def text(x,y,t,size=3.4,cl=ink):
 c.setFont('Helvetica-Bold',size);c.setFillColor(color(cl));c.drawCentredString(x,y,t)
for row in [0,1]:
 for col in range(4):
  label='AB'[row]+str(col+1);c.saveState();c.scale(mm,mm);text(65,191,f'D18  /  {label}      A4  100%    NO SCALING',4.3);text(199,191, 'BACK / WALL     [ A1 A2 A3 A4 ]' if row==0 else 'FRONT / USER    [ B1 B2 B3 B4 ]',4,teal)
  c.saveState();p=c.beginPath();p.rect(36,30,225,150);c.clipPath(p,stroke=0);c.translate(36+450-225*col,30-150*(1-row))
  box(-450,0,900,300,'#FFFFFF');c.setDash(1,2)
  for y in [26,293]:line(-450,y,450,y,teal,.35)
  for x in range(-400,401,50):line(x,0,x,300,'#9FAEB4',.2)
  c.setDash();box(-40,210,80,90,pale,teal)
  c.setDash(2,1);line(-22.5,213,-22.5,299,teal);line(22.5,213,22.5,299,teal);c.setDash()
  for s in [-1,1]:
   def poly(coords):
    p=c.beginPath();p.moveTo(coords[0][0]*s,coords[0][1]);[p.lineTo(x*s,y) for x,y in coords[1:]];p.close();c.setStrokeColor(color(red));c.setFillColor(color('#F9CDC1'));c.drawPath(p,fill=1)
   poly([(330,14),(448,1.6),(450,65),(450,81),(310,81),(310,22),(330,22)])
   for x,w,a,b in [(428,22,81,300),(124.4,23.6,22,80)]:box(x if s>0 else -x-w,a,w,b-a,'#F9CDC1',red)
   box(-330 if s<0 else 0,12,330,10,'#F9CDC1',red)
   box(-124 if s<0 else 0,22,124,58,'#F9CDC1',red)
   text(s*379,43,'A1  /  KEEP CLEAR',3.5,red);text(s*66,50,'F0  /  KEEP CLEAR',3.5,red)
   text(s*270,34,'TOE LINE   Y = 26',3.1,teal);text(s*11,242,'POST',3,teal);text(s*11,234,'22.5',3,teal);line(s*275,23,s*275,30,teal,.5);text(s*275,40,'X = +/-275',3,teal);text(s*96,221,'OPENING 80 x 90  /  POST 45',3,teal)
   text(s*175,97,'Z 48  /  R0',3.5,teal);text(s*175,193,'Z 48  /  R0',3.5,teal)
   text(s*157,282,'Y = 293  /  BASE REAR LIMIT',3,teal)
   for x in range(50,451,50):text((x-5)*s,139,str(x*s),2.7)
  box(-17,82,34,121,'#F9CDC1',red)
  for sx in [-1,1]:text(sx*8.5,146,'R4',3.6,red);text(sx*8.5,138,'FOOT',3,red)
  for y in [59,79]:line(-325,y,325,y,teal)
  for y in [85,105,180,200]:line(-428,y,428,y,teal)
  c.setDash(2,1);c.setStrokeColor(color(brown));c.setLineWidth(.4);c.rect(-425,84,175,210);c.setDash();text(-336,244,'FUTURE  /  175 x 210',4,brown);text(-336,235,'KEEP EMPTY',3,brown)
  c.setDash(1,1);line(0,0,0,300,ink,.7);c.setDash();c.restoreState();c.setStrokeColor(color(ink));c.setLineWidth(.25);c.rect(36,30,225,150)
  for x in (36,261):
   for y in (30,180):
    for dx,dy in [(1 if x==261 else -1,0),(0,1 if y==180 else -1)]:line(x+dx,y+dy,x+5*dx,y+5*dy)
  text(56,19,'CUT 225 x 150 mm',3.3);text(115,19,label,5);line(161,18,261,18)
  for x in range(161,262,10):line(x,16,x,20)
  text(211,21,'CHECK 100 mm',3.2);c.restoreState();c.showPage()
c.save()
