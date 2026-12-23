from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).parent
im=Image.open(p/'rails.png').convert('RGB');d=ImageDraw.Draw(im)
ink='#103a41';fg='#fbfffc';teal='#076e68'
font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',32)
def label(x,y,text,lines):
 for line in lines:
  d.line(line,fill=fg,width=8,joint='curve');d.line(line,fill=teal,width=4,joint='curve')
  a,b=line[-1];d.ellipse((a-10,b-10,a+10,b+10),fill=teal,outline=fg,width=4)
 box=d.textbbox((x,y),text,font=font,anchor='mm');d.rounded_rectangle((box[0]-24,y-36,box[2]+24,y+36),12,fill=ink);d.text((x,y),text,font=font,anchor='mm',fill=fg)
label(343,91,'展示台　888 mm × 2',[[(239,118),(239,185),(209,270)],[(324,118),(324,202),(253,346)]])
label(1300,141,'R4　双槽中撑，直接落桌',[[(1147,171),(1147,229),(946,373)]])
label(484,660,'前框上梁　650 mm',[[(599,639),(721,534),(789,395)]])
label(1235,711,'前框下梁　650 mm',[[(1106,700),(986,600),(971,486)]])
im.save(p/'support.png')
