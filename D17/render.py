"""Blender background: blender -b -P D17/render.py -- hero explode inside module"""
from pathlib import Path
import json,sys
folder=Path(__file__).resolve().parent
src=folder.parent/'D15'/'study.py';exec(src.read_text().split('def bot(')[0]);P=folder
for mode in args:
 if mode not in ('hero','explode','inside','module','rails'):continue
 start();mats={'alu':metal,'dark':charcoal,'white':white,'black':dark,'stand':mat('445568',.5),'lcd':ink,'reserve':mat('DE8A2F')};ins=mode=='inside';exp=mode=='explode';mod=mode=='module'
 if ins or mode=='rails':mats['stand']=mat('EC8845');mats['alu']=mat('468F94',.4)
 for a in json.loads((P/'parts.json').read_text()):
  k=a['id'];g=a['group']
  if mode=='rails' and k not in ('F0','F6','F7','F8','R0','R1L','R1R','BASE','POST'):continue
  if mod and g!='screen' or g=='reserve' or (ins and (g=='lid' or k in ('F1','F3'))) or (exp and g=='stand'):continue
  me=b.data.meshes.new(k);me.from_pydata(a['v'],[],a['f']);ob=b.data.objects.new(k,me);b.context.collection.objects.link(ob);finish(ob,mats[a['color']],.42 if k not in ['S0','S1','S2'] else .13)
  if exp:ob.location=a['move']
  if mod:ob.location=(0,(a['move'][1]+70)*1.25,0)
  if k=='LCD':screen(222,55.5,(0,16.1+ob.location.y,45),mat('000000',emit=1.75,img='../D15/lcd.png'))
 if ins:
  # illustrative cable curves; not part of solid check
  for x,u,col in [(-264,-236,mat('C67B20')),(-155,-155,mat('0A4B7D')),(155,155,mat('0D807B'))]:
   tube([(x,-40,3),(x,-11,9),(x,15,17),(x,50,27),(u,94,39),(u,170,30),(u,265,23),(u,316,18)],col,2.2)
  for x in [-32,32]:tube([(x,51,47),(x,94,39),(x,137,37),(x*3,184,32),(x*4,260,24),(x*5,320,14)],ink,2.6)
 if not mod and not exp:cube((0,80,-14),(1300,780,28),oak,3)
 else:cube((0,0,-60 if not mod else -15),(7000,5000,8),mat('ACB8BB'),2)
 lamp((-510,-560,860),(0,100,45),16,820,(1,.93,.87));lamp((570,-150,550),(0,100,40),7,600,(.78,.9,1));lamp((-85,680,650),(0,120,30),9,660,(.97,.97,1))
 c,t,scale,h={'rails':((285,-900,800),(0,148,37),1050,825),'hero':((320,-1320,570),(0,137,44),1030,805),'inside':((140,-490,1360),(0,140,22),1050,750),'explode':((505,-1240,940),(0,75,50),1270,988),'module':((557,-440,370),(0,9,45),410,1150)}[mode]
 camera(c,t,50);sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=scale;sc.cycles.samples=6 if test else 16
 render(mode,1800,h)
