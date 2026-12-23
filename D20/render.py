"""Blender background: blender -b -P D20/render.py -- closed open detail lifted inside rails"""
from pathlib import Path
import json,sys
folder=Path(__file__).resolve().parent
src=folder.parent/'D15'/'study.py';exec(src.read_text().split('def bot(')[0]);P=folder
for mode in args:
 if mode not in ('frame','complete','bench','jig','partial','modules','inside'):continue
 start();mats={'alu':metal,'dark':charcoal,'white':white,'black':dark,'stand':mat('445568',.5),'lcd':ink,'reserve':mat('DE8A2F')}
 ins=mode=='inside';trial=mode in ('bench','jig');exp=mode=='modules'
 if ins or mode=='frame':mats['stand']=mat('EC8845');mats['alu']=mat('468F94',.4)
 for a in json.loads((P/('bench.json' if trial else 'parts.json')).read_text()):
  k=a['id'];g=a['group'];u=a['unit']
  if mode=='frame' and u not in ('front','rear','stand'):continue
  if mode=='partial' and u not in ('front','rear','stand','key','xbox','coverR','deck3R'):continue
  if g=='reserve' or (ins and (g=='lid' or g=='cover' or u=='visor')) or (exp and g=='stand'):continue
  me=b.data.meshes.new(k);me.from_pydata(a['v'],[],a['f']);ob=b.data.objects.new(k,me);b.context.collection.objects.link(ob);finish(ob,metal if k in ('M3','N3') else mats[a['color']],.34 if k not in ['S0','S1','S2','M3','N3','J1'] else .1)
  if exp:
   if u in ('key','xbox','control','mouse','screen') and k!='N3':ob.location=(0,-120 if u=='screen' else -83 if u in ('key','mouse') else -42,0)
   if u.startswith('cover'):ob.location=(0,-90,10)
   if u.startswith('deck'):ob.location=(0,0,90 if '2' in u else 55)
   if u=='visor':ob.location=(0,0,40)
   if u.startswith('audio'):ob.location=(-60 if u.endswith('L') else 60,0,0)
  if mode=='jig':
   if k=='P1':ob.location=(0,-75,0)
   if k=='M3':ob.location=(0,-100,0)
   if k=='N3':ob.location=(-20,0,0)
  if k=='LCD':screen(222,55.5,(0,16.1+ob.location.y,45),mat('000000',emit=1.75,img='../D15/lcd.png'))
 if ins:
  for (radius,points),col in zip(json.loads((P/'routes.json').read_text()),[mat('C67B20'),mat('0A4B7D'),mat('0D807B'),ink,ink]):tube(points,col,radius)
 if not exp:cube((0,80,-14),(1300,780,28),oak,3)
 else:cube((0,0,-60),(7000,5000,8),mat('ACB8BB'),2)
 lamp((-510,-560,860),(0,100,45),16,820,(1,.93,.87));lamp((570,-150,550),(0,100,40),7,600,(.78,.9,1));lamp((-85,680,650),(0,120,30),9,660,(.97,.97,1))
 c,t,scale,h={
  'frame':((298,-920,714),(0,148,37),1150,750),
  'inside':((150,-500,1360),(0,140,22),1150,705),
  'bench':((-160,-230,163),(0,46,44),154,1460),
  'jig':((-390,-222,230),(0,0,43),270,1130),
  'modules':((350,-1100,845),(0,97,80),1330,870),
 }.get(mode,((255,-1230,590),(0,135,58),1110,690))
 camera(c,t,50);sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=scale;sc.cycles.samples=6 if test else 16
 render(mode,1800,h)
