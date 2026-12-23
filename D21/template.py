"""Vector 1:1 gauge from actual Z=0 faces of D21, via PyMuPDF."""
import json,fitz
from pathlib import Path
root=Path(__file__).parent;mm=72/25.4; data=json.loads((root/'parts.json').read_text())
ink=(.08,.19,.24);green=(.05,.48,.43);orange=(.87,.37,.12)
src=fitz.open();sheet=src.new_page(width=1000*mm,height=320*mm)
def xy(x,y):return ((500+x)*mm,(320-y)*mm)
def label(p,x,y,s,pt=9,c=ink):p.insert_text((x*mm,y*mm),s,fontsize=pt,color=c,fontname='helv')
areas={}
for o in data:
 if o['unit']=='reserve':continue
 isbase=o['id']=='BASE';area=0;shape=sheet.new_shape();color=(1,.86,.75) if isbase else (.75,.9,.88)
 for face in o['f']:
  a,b,c=[o['v'][i] for i in face]
  if a[2] or b[2] or c[2]:continue
  shape.draw_polyline([xy(*q[:2]) for q in (a,b,c,a)])
  area+=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2
 if area:
  shape.finish(color=color,width=.08,fill=color);shape.commit()
  if o['unit'] in ('front','rear'):areas[o['id']]=round(area,2)
for x in [-275,0,275]:sheet.draw_line(xy(x,0),xy(x,320),color=ink,dashes='[4 6]',width=.5)
for y in [26,69,298]:sheet.draw_line(xy(-500,y),xy(500,y),color=orange if y==26 else green,dashes='[4 6]',width=.7)
for x in [0,-275,275]:label(sheet,x+502,311,'X='+str(x))
for x in [12,278,529,778]:
 for y in [26,69,298]:label(sheet,x,318-y,'Y='+str(y),9,ink)
for s in [-1,1]:
 for x,y,t in [(98,272,'B3'),(248,175,'B1'),(483,175,'B2'),(133,43,'F6'),(185,43,'F6'),(298,43,'F6'),(373,40,'F11')]:label(sheet,500+s*x-3,320-y,t)
label(sheet,487,190,'B0');label(sheet,504,75,'POST');label(sheet,535,297,'TOE DATUM',8,orange)
doc=fitz.open()
for row in range(2):
 for col in range(4):
  tile=('AB'[row])+str(col+1);p=doc.new_page(width=297*mm,height=210*mm)
  target=fitz.Rect(23.5*mm,23*mm,273.5*mm,183*mm)
  p.show_pdf_page(target,src,0,clip=fitz.Rect(col*250*mm,row*160*mm,(col+1)*250*mm,(row+1)*160*mm))
  p.draw_rect(target,color=ink,width=.5)
  label(p,23.5,16,'D21   /   '+tile+'      1:1     PRINT 100%      A1  A2  A3  A4   /   B1  B2  B3  B4',12)
  label(p,217,16,'WALL   /   + Y     (TOP)',10,green)
  label(p,24,193,'TEAL: DOCK FEET',10,green);label(p,63,193,'ORANGE: STAND ESTIMATE',10,orange);label(p,120,193,'CUT ON BORDER',10)
  for i in range(11):
   x=173.5+10*i;p.draw_line((x*mm,190*mm),(x*mm,(194 if i%5==0 else 192)*mm),color=ink)
  p.draw_line((173.5*mm,190*mm),(273.5*mm,190*mm),color=ink);label(p,212,198,'100 mm',9)
  p.draw_rect(fitz.Rect(277*mm,65*mm,287*mm,143.6*mm),color=green,width=.5)
  p.insert_text((283*mm,132*mm),'78.6 mm  /  HEIGHT GAUGE',rotate=90,fontsize=9,color=green)
doc.save(root/'D21-footprint.pdf',garbage=4,deflate=True)
assert len(doc)==8 and abs(target.width/mm-250)<.01
(root/'areas.json').write_text(json.dumps(areas,indent=1));print('8 sheets, 250 x 160 mm trim, feet:',areas)
