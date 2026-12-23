from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path(__file__).parent
font=lambda size:ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',size)
navy='#182433';teal='#006c60';bg='#eff1f0'
def put(x,y,s,n,c=navy):d.text((x,y),s,font=font(n),fill=c,anchor='lm')
def place(name,x,y,w):
 a=Image.open(p/(name+'.png')).convert('RGB');out.paste(a.resize((w,round(w*a.height/a.width)),Image.Resampling.LANCZOS),(x,y))
out=Image.new('RGB',(1920,896),bg);d=ImageDraw.Draw(out)
for i,(k,t,sub) in enumerate(zip('ABCD',['雾白 · 直线','黑白 · 微折面','石墨 · 夜游','钛灰 · 工业'],['浅色面板   /   平直双翼','黑色中段   /   双翼内收 6°','低位蓝紫灯   /   黑色格栅','橙色护条   /   外露紧固件'])):
 x=20+i%2*948;y=16+i//2*438
 d.rounded_rectangle((x,y,x+930,y+425),12,'#ffffff');d.rounded_rectangle((x+16,y+11,x+71,y+65),9,teal if i==1 else navy);put(x+33,y+39,k,30,'white');put(x+93,y+40,t,32);put(x+522,y+40,sub,24,'#4c5a65')
 if i==1:put(x+355,y+39,'推荐',24,teal)
 place(k+'-detail',x,y+77,930)
out.save(p/'compare.jpg',quality=94,subsampling=0)
out=Image.new('RGB',(1560,1360),bg);d=ImageDraw.Draw(out)
for y,k,t,sub in [(0,'tray','01   拿掉桌板看内部','靠墙：插排与电源砖      /      靠人：独立信号线槽'),(660,'installed','02   从座位下方看','五片可拆挡板      /      底部开放      /      两端出线')]:
 put(38,y+40,t,34);put(726,y+40,sub,28,teal);place(k,0,y+80,1560)
out.save(p/'under.jpg',quality=93,subsampling=0)
for key in ['compare','under']:
 im=Image.open(p/(key+'.jpg'));im.thumbnail((850,750));im.save('/private/tmp/'+key+'-15.jpg',quality=90)
