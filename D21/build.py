"""D21/C mechanical dry fit (mm). Run python build.py with numpy + manifold3d 4.
X right, Y toward wall (0..312.4), Z up. S1 and S2 reuse the D09 geometry; S1 trimmed to 72 mm.
"""
from pathlib import Path
from math import sin,cos,radians,tan
from collections import Counter
import numpy as np, manifold3d as mf, json,struct,itertools
M=mf.Manifold; P=Path(__file__).resolve().parent; st=P/'STL';data=[];objects=[];bom={}
def box(a,b,c,d,e,f):return M.cube((b-a,d-c,f-e)).translate((a,c,e))
def cyl(x,y,z,r,h):return M.cylinder(h,r,r,32).translate((x,y,z))
def hole(x,z,y0,y1,r):return cyl(x,-z,y0,r,y1-y0).rotate((-90,0,0))
def flip(m,s):return m if s==1 else m.mirror((1,0,0))
def shifted(m):return m.translate(tuple(-v for v in m.bounding_box()[:3]))
def hull(points):return M.hull_points(np.asarray(points,dtype=float))
def mesh(m):
 a=m.to_mesh();v=a.vert_properties[:,:3];return v,a.tri_verts
fmt=np.dtype([('n','<f4',(3,)),('t','<f4',(3,3)),('a','<u2')])
def save(m,dest):
 v,f=mesh(m);a=np.zeros(len(f),dtype=fmt);a['t']=t=v[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(n,axis=1);assert length.min()>0,dest
 a['n']=n/length[:,None];dest.write_bytes(struct.pack('<80sI',b'D21 C fit | mm',len(f))+a.tobytes())
def read(dest):
 a=np.frombuffer(dest.read_bytes()[84:],dtype=fmt)['t'];v,f=np.unique(a.reshape(-1,3),axis=0,return_inverse=True);f=f.reshape(-1,3).astype(np.uint32);e=Counter((int(t[j]),int(t[(j+1)%3])) for t in f for j in range(3));assert all(c==e[(b,a)]==1 for (a,b),c in e.items()),dest
 m=M(mf.Mesh(v,f));assert m.status()==mf.Error.NoError and m.volume()>0 and len(m.decompose())==1,dest
 return m
front=(90,0,0);side=(0,-90,0);flat=(0,0,0);down=(180,0,0)
unit=""
units=[]
def put(code,title,m,color,group,move,rot=flat,real=True):
 assert m.status()==mf.Error.NoError and not m.is_empty(),code
 if real:
  dest=st/(code+'.stl');p=shifted(m.rotate((0,0,rot[2])).rotate((rot[0],0,0)) if code.startswith("A") else m.rotate(rot))
  if code not in bom:
   save(p,dest)
   r=read(dest);dims=r.bounding_box()[3:];assert max(dims[:2])<=248.01 and max(dims)<=250.01,(code,dims);bom[code]=[title,0,color,' × '.join(f'{x:g}' for x in dims),round(r.volume()/1000,1)]
  else:
   r=read(dest);assert abs(r.volume()-p.volume())<.04,code
   # Repeated identifiers must really be the same print, up to a rigid rotation.
   assert (p-r).volume()<.05,(code,(p-r).volume())
  bom[code][1]+=1
 units.append(unit);objects.append((code,m));v,f=mesh(m);data.append(dict(id=code,unit=unit,title=title,color=color,group=group,move=move,v=v.astype(float).round(4).tolist(),f=f.tolist()))
WALL=1.5
TOE_WIDTH=550; POST_WIDTH=45; POST_OPENING=80
def along(a,b,y,z,r):return M.cylinder(b-a,r,r,48).rotate((0,90,0)).translate((a,y,z))
def beam(code,L,y,z,group):
 h=L/2
 rail=along(-h,h,y,z,6)-along(-h-1,h+1,y,z,6-WALL)
 put(code,f'圆管 {L} × Ø12 × 1.5',rail,'alu',group,(0,0,0),real=False)
def trough(a,b,y,base):
 return along(a,b,y,base+6.3,6.3)+box(a,b,y-6.3,y+6.3,base+6.3,base+18)
# Four rails in two vertical planes. The two long side bridges receive BOTH pairs.
unit='front'
for z,code in [(35,'F10'),(66,'F0')]:beam(code,750,69,z,'frame')
unit='rear'
for z in (30,60):beam('R0',988,298,z,'rear')
# M4 button head envelopes; 7 AF hex nuts. Slots are open from one cheek only.
def fast(x,y,from_top,s):
 if from_top:
  sh=cyl(x,y,56,2,16)+cyl(x,y,72,4,2.4)
  nut=M.cylinder(3.2,7/np.sqrt(3),7/np.sqrt(3),6).translate((x,y,58.7))-cyl(x,y,58,2.1,5)
 else:
  sh=hole(x,y,285,310,2)+hole(x,y,310,312.4,4)
  nut=M.cylinder(3.2,7/np.sqrt(3),7/np.sqrt(3),6).rotate((-90,0,0)).translate((x,287.7,y))-hole(x,y,287,292,2.1)
 for k,m in [('M4D' if from_top else 'M4B',sh),('N4',nut)]:
  put(k,('M4×16' if from_top else 'M4×25') if k!='N4' else 'M4 螺母',flip(m,s),'dark','fixings',(0,0,0),real=False)
def topnut(m,x,y,entry):
 return m-cyl(x,y,54,2.3,15)-box(min(entry,x-4.4),max(entry,x+4.4),y-3.8,y+3.8,58.3,62.3)
def nose(a,b):
 return box(a,b,58,80,20,72)-along(a-1,b+1,69,35.3,6.3)-trough(a-1,b+1,69,60)
# Short spine terminates before the stand hub. Two independent nut slots.
spine=box(-18,18,80-1,204,0,66)+box(-18,18,61.5,80,0,20)+nose(-18,18)
spine-=box(-19,19,119,187,9,50)
for s in (-1,1):spine=topnut(spine,9*s,100,19*s)
put('B0','前中撑',spine,'white','rear',(0,0,0),side)
for s,k in [(-1,'L'),(1,'R')]:
 unit='rear'
 for t,a,b in [('B1',230,266),('B2',466,500),('B3',86,110)]:
  center=(a+b)/2
  if t=='B1':
   m=nose(a,b)+box(a,b,79,298,20,66)+box(a,b,120,298,0,25)
   m-=box(a-1,b+1,135,251,9,50)
   for x,edge in [(239,a-1),(257,b+1)]:
    for y in (100,270):m=topnut(m,x,y,edge)
  elif t=='B2':
   m=box(a,b,82,298,0,66)-box(a-1,b+1,113,250,9,50)
   for y in (100,270):m=topnut(m,483,y,a-1)
  else:m=topnut(box(a,b,255,298,0,66),98,270,a-1)
  cap=box(a,b,298,310,0,66)
  for z in [30,60]:
   bore=along(a-1,b+1 if t!='B2' else 494.8,298,z+.3,6.3)
   m-=bore;cap-=bore
  for z in [13,45]:
   h=hole(center,z,283,312,2.3);m-=h+box(a-1,center+4.4,287.3,291.3,z-3.8,z+3.8);cap-=h
   fast(center,z,False,s)
  # H1/H3 are interchangeable across both sides.
  for code,desc,piece in [(t,{'B1':'跨接纵梁','B2':'外支架','B3':'后内脚'}[t],m),('H'+t[1],'后管压盖 '+t,cap)]:
   put(code+(k if code not in ('H1','H3') else ''),desc,flip(piece,s),'white','rear',(0,0,0),(0,90*(s if code not in ('H1','H3') else 1),0))
 for i,(a,b) in enumerate([(.4,247.5),(248.3,494.5)]):
  unit='deck'+str(i+2)+k
  lid=box(a,b,81,310,66,72)
  if not i:lid-=box(-1,40,210,311,65,73)
  u=155 if not i else 315
  lid-=box(u-17,u+17,287,311,65,73)+cyl(u,287,65,17,9)
  for y in [98,154,200,259]:
   lo=(111 if y>210 else 19) if not i else 267;hi=229 if not i else 465
   lid+=box(lo,hi,y,y+5,50,67)
  # Paired transverse ribs coupled by a central longitudinal web.
  x=172 if not i else 370
  lid+=box(x,x+5,98,264,50,67)
  for y,xs in [(100,[9,239] if not i else [257,483]),(270,[98,239] if not i else [257,483])]:
   for x in xs:
    lid-=cyl(x,y,65,2.3,8);fast(x,y,True,s)
  put('R'+str(i+2)+k,('内' if not i else '外')+'锁固展示盖 '+k,flip(lid,s),'white','lid',(0,0,70),down)
def post(x):
 m=box(x,x+16,20,81,0,72)-box(x-1,x+17,69,82,-1,20)
 m-=trough(x-1,x+17,69,60)+along(x-1,x+17,69,35.3,6.3)
 m-=box(x-1,x+7.55,25.3,28.5,47,53)+box(x+8.45,x+17,25.3,28.5,47,53)
 for c in [x+4,x+12]:m-=hole(c,50,19,36,1.8)
 return m
# Screen and its shelf slide as one unit. Back-down print; open screw and cable corridors.
unit='screen'
tray=box(-124,124,12,61,0,3.3)+box(-124,124,12,61,75.6,78.6)
for x in [-101,88]:tray+=box(x,x+13,58,61,2,77)
put('S4','副屏独立托架',tray,'white','screen',(0,-105,0),(-90,0,0))
unit='visor'
visor=box(-124,124,61.5,80,72,78)+box(-124,124,61.5,62.6,65,74)+box(-124,124,75.4,80,65,74)
visor-=box(-19,19,61,81,64,72)
put('S5','副屏后沿遮杆条',visor,'white','visor',(0,0,30),down)
for s,k in [(-1,'L'),(1,'R')]:
 unit='front'
 for x in (125,177,290):put('F6','通用双孔立座',flip(post(x),s),'white','frame',(0,0,0),side)
 # End stops: two blind tube bores and two independent speaker registration holes.
 end=box(366,380,14,81,0,78)-along(365,375.7,69,35.3,6.3)-along(365,375.7,69,66.3,6.3)
 for y in (30,51):end-=along(373,381,y,50,2.25)
 put('F11'+k,'前管盲孔端脚',flip(end,s),'white','frame',(0,0,0),(0,90*s,0))
 unit='cover'+k
 a,b=306.4,365.6
 # constant X section, printable on either cheek. 8 mm registration; no press fit.
 cover=box(a,b,12,18,0,78)+box(a,b,17,80,72,78)+box(a,b,17,42,0,5)
 cover+=box(a,b,59,62.6,64,73)+box(a,b,75.4,79,64,73)
 # finger recess on the accessible face
 cover-=box(a-1,b+1,11,15,9,16)
 put('K1','双挡边提拉罩',flip(cover,s),'white','cover',(0,-102,10),side)
 # Each front cartridge owns its own top return. The whole L profile slides out horizontally.
 for small in [True,False]:
  code=('P1' if small else ('P2' if s<0 else 'P3'))
  unit=('key' if s<0 else 'mouse') if small else ('xbox' if s<0 else 'control')
  a,b,bolts=(125.4,184.6,(129,181)) if small else (185.4,305.6,(189,302))
  face=box(a,b,15,20,0,78)+box(a,b,19,80,72.5,78)
  if code!='P3':
   x,z,r=(155,25,6) if small else (264,30,9)
   face-=box(x-r,x+r,14,21,-1,z)+hole(x,z,14,21,r)
  for x in bolts:
   face-=hole(x,50,14,21,1.8)
   screw=hole(x,50,15,31,1.5)+hole(x,50,12.5,15,2.8)
   nut=M.cylinder(2.4,5.5/np.sqrt(3),5.5/np.sqrt(3),6).rotate((-90,0,0)).translate((x,25.3,50))-hole(x,50,24,29,1.55)
   for ident,title,m in [('M3','M3 × 16 盘头螺钉',screw),('N3','M3 六角螺母 5.5 对边',nut)]:put(ident,title,flip(m,s),'dark','fixings',(0,-110,0) if ident=='M3' else (0,0,0),real=False)
  put(code,{'P1':'键鼠独立出线舱','P2':'手柄独立出线舱','P3':'控制区可换盲舱'}[code],flip(face,s),'black','panels',(0,-100,0),front)
 unit='audio'+k
 # Speaker box printed back down. Local +Y is inward from grille.
 def loc(m):return flip(m.rotate((0,0,-6)).translate((380.6,14,0)),s)
 case=box(0,118,0,65,0,78)-box(4,114,-1,3.6,5,73)-box(5,113,3,12,6,72)-box(8,110,11,61,9,69)-hole(22,36,60,67,4)
 case=loc(case)^box(-500,500,-1,81,0,78)
 for y in [30,51]:
  case-=flip(along(379,389,y,50,2.25),s)
  put('D4','Ø4 × 14 定位销',flip(along(374,388,y,50,2),s),'alu','pins',(s*55,0,0),real=False)
 put('A1'+k,'音箱壳 '+k,case,'white','audio',(s*82,0,0),(-90,0,s*6))
 grille=box(4.4,113.6,.4,3.6,5.4,72.6)
 for j in range(-11,12):
  u=59+4.4*j;grille-=box(u-1.25,u+1.25,-1,5,11,67)
 put('A2','竖栅面罩',loc(grille),'black','audio',(s*88,-104,0),(90,0,s*6))
 put('A3','扬声器安装白板（未开孔）',loc(box(5.4,112.6,8,12,6.4,71.6)),'dark','audio',(s*84,-49,0),(90,0,s*6))
# Independent display drawer: corner locations from D09. Front lip at y=14.
unit='screen'
def orient(m):return m.rotate((-90,0,0))
put('S1','裸屏前框',orient(read(P.parent/'D20/STL/S1.stl')).translate((-124,14,78.3))^box(-125,125,13,23,3.3,75.3),'black','screen',(0,-137,0),front)
carrier=box(-124,124,54.4,57.4,3.3,75.3)
for x in [-120,120]:
 for z in [14.3,64.3]:
  carrier-=hole(x,z,53,59,1.6)
  tab=read(P.parent/'D20/STL/S2.stl').translate((-10,-5,0));tab=flip(tab,1 if x>0 else -1)
  put('S2','软垫限位压片',orient(tab).translate((x,22,z)),'black','screen',(0,-90,0),front if x>0 else (90,0,180))
  spacer=hole(x,z,24.4,54.4,2.5)-hole(x,z,24,55,1.35)
  put('S0','M2.5 隔柱 30 mm',spacer,'alu','screen',(0,-70,0),real=False)
for x in [-95,-70,-45,-20,5,30,55,80,105]:
 for z in (15,63):carrier-=box(x-6,x+6,53,59,z-2,z+2)
for x in [-65,0,65]:carrier-=box(x-23,x+23,53,59,30,60)
put('S3','副屏背托',carrier,'dark','screen',(0,-41,0),front)
put('LCD','裸屏示意 231 × 64.3 × 4.8',box(-115.5,115.5,16.2,21,7.15,71.45),'lcd','screen',(0,-112,0),real=False)
# Five cable hooks under the low rear tube. Strap around hook and pipe.
clip=box(-10,10,290,306,19,27)-along(-11,11,298,30,6.25)-box(-2.8,2.8,289,307,20.5,22.5)
clip+=box(-10,-7,290,306,4,20)+box(-10,6,290,306,4,7)+box(3,6,290,306,7,10)
for i,x in enumerate([-213,-155,-130,130,155]):
 unit='clip'+str(i);put('C1','后下管线钩',clip.translate((x,0,0)),'dark','rear',(0,0,-4),side)
for name,m in [('J1',M.cylinder(68,6,6,48)-cyl(0,0,-1,4.5,70)),('T0',shifted((post(0)^box(-1,17,19,82,42,86)).rotate(side)))]:
 save(m,P/'check'/(name+'.stl'));read(P/'check'/(name+'.stl'))
unit='stand'
# Clearance volumes, never exported as printable components.
base=box(-POST_WIDTH/2,POST_WIDTH/2,228,271,0,15)
for s in [-1,1]:
 for x,y in [(TOE_WIDTH/2-12,38),(60,281)]:base+=hull([(u+12*cos(i*np.pi/32),v+12*sin(i*np.pi/32),z) for u,v in [(x*s,y),(0,253)] for i in range(64) for z in [0,15]])
put('BASE','脚尖总宽 550 · 脚形示意',base,'stand','stand',(0,0,0),real=False)
put('POST','中心立柱 45 · 纵深示意',box(-POST_WIDTH/2,POST_WIDTH/2,228,271,15,170),'stand','stand',(0,0,0),real=False)
unit='reserve'
put('FUTURE','未来收线净空 175 × 210 × 48',box(-450,-275,81.5,291.5,0,48),'reserve','reserve',(0,0,0),real=False)
# Pairwise solid interference test, plus closed surface validation on actual STL files.
count=0;errors=[]
for (a,m),(b,n) in itertools.combinations(objects,2):
 A=m.bounding_box();B=n.bounding_box()
 if any(min(A[i+3],B[i+3])-max(A[i],B[i])<1e-5 for i in range(3)):continue
 v=(m^n).volume();count+=1
 if v>.001:errors.append((a,b,v))
print('overlaps',errors);assert not errors
(P/'parts.json').write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False));(P/'bom.json').write_text(json.dumps(bom,indent=1,ensure_ascii=False));print(len(data),'solids;',len(bom),'print files;',sum(t[1] for t in bom.values()),'pieces;',count,'boolean checks')

assert np.allclose(base.bounding_box(),[-275,26,0,275,293,15])
# Also check if 550 mm was a centre-to-centre reading (same 24 mm nominal foot width).
wide=base.scale((287/275,1,1))
assert all((m^wide).volume()<.001 for a,m in objects if a!='BASE')
# Front posts and both tubes assembled together, end feet attached from outside.
contacts={}
for code,rail in objects:
 if code not in ('R0','F0','F10'):continue
 on=sorted(name for name,obj in objects if obj is not rail and (obj^rail.translate((0,0,-.08))).volume()>.001)
 contacts[code+str(rail.bounding_box()[2])]=on
 if code=='R0':assert on==sorted(['B1L','B1R','B2L','B2R','B3L','B3R','H1','H1','H2L','H2R','H3','H3']),on
 else:assert on==sorted(['F6']*6+['F11L','F11R','B1L','B1R','B0']),on
print('4 pipes: all nominal saddles seated')
# Straight clearance prisms around illustrative cable routes; rear lower rail is crossed underneath.
routes=[];cables=[]
for x,u in [(-264,-213),(-155,-155),(155,155)]:
 routes.append((2.2,[(x,-40,3),(x,15,18),(x,26,22),(u,54,24),(u,75,25),(u,115,30),(u,180,33),(u,235,23),(u,282,14),(u,322,14)]))
for x in [-55,55]:
 s=1 if x>0 else -1
 routes.append((2.6,[(x,51,47),(x,79,47),(x,122,39),(s*90,171,34),(s*130,216,28),(s*130,275,14),(s*130,322,14)]))
for r,pts in routes:
 for a,b in zip(pts,pts[1:]):
  shell=M.cube((2*r+.8,)*3,True);sweep=(shell.translate(a)+shell.translate(b)).hull();cables.append(sweep)
  for name,m in objects+[('wide',wide)]:
   if any(min(i,j)<max(k,l) for i,j,k,l in zip(sweep.bounding_box()[3:],m.bounding_box()[3:],sweep.bounding_box(),m.bounding_box())):continue
   assert (m^sweep).volume()<.001,(name,a,b)
(P/'routes.json').write_text(json.dumps(routes));print('5 cable reference sweeps OK')
# Removal envelopes for deck (after removing screws), visor, screen, front units, side speakers.
verified=set()
def clear(u,path):
 for group,(name,m) in zip(units,objects):
  if group!=u:assert (m^path).volume()<.001,(u,name,(path^m).volume())
 verified.add(u)
clear('screen',box(-124,124,-93,57.4,0,78.6)+box(-124,124,57,61,0,3.3)+box(-124,124,57,61,75.6,78.6)+box(-101,-88,57,61,3,77)+box(88,101,57,61,3,77))
for s,k in [(-1,'L'),(1,'R')]:
 for a,b,tag in [(125.4,184.6,'key' if s<0 else 'mouse'),(185.4,305.6,'xbox' if s<0 else 'control')]:
  clear(tag,flip(box(a,b,-85,20,0,78)+box(a,b,-81,80,72.5,78),s))
 clear('audio'+k,flip(box(380.59,580,0,80,0,78)+along(374,460,30,50,2)+along(374,460,51,50,2),s))
 for i,(a,b) in enumerate([(.4,247.5),(248.3,494.5)]):
  path=box(a,b,81,310,66,135)
  if not i:path-=box(-1,40,210,311,65,136)
  for y in [98,154,200,259]:
   lo=(111 if y>210 else 19) if not i else 267;hi=229 if not i else 465
   path+=box(lo,hi,y,y+5,50,67)
  x=172 if not i else 370;path+=box(x,x+5,98,264,50,67)
  clear('deck'+str(i+2)+k,flip(path,s))
 path=box(306.4,365.6,12,18,0,88)+box(306.4,365.6,17,42,0,15)+box(306.4,365.6,17,80,72,88)
 for y,Y in [(59,62.6),(75.4,79)]:path+=box(306.4,365.6,y,Y,64,84)
 clear('cover'+k,flip(path+box(306.4,365.6,-90,18,10,88)+box(306.4,365.6,-85,42,10,15)+box(306.4,365.6,-85,80,74,88),s))
clear('visor',visor+box(-124,124,61.5,80,72,120)+((box(-124,124,61.5,62.6,65,100)+box(-124,124,75.4,80,65,100))-box(-19,19,61,81,64,72)))
# Cable hooks move down 3 mm then slide backwards once detached from wire and strap.
for i,x in enumerate([-213,-155,-130,130,155]):
 clear('clip'+str(i),(clip+box(-10,10,290,306,1,20)+box(-10,10,290,343,1,24)).translate((x,0,0)))
assert verified==set(units)-{'front','rear','stand','reserve'}
assert max(m.bounding_box()[5] for (n,m) in objects if n!='POST')<=78.601
print('removal checks',len(verified),'max Z 78.6 mm')
# First plate: actual right inner rear foot, cap, two gauges and a slice of the inner cover.
bench=[];bm=[]
for a,(code,m) in zip(data,objects):
 if code=='R2R' or (code in ('B3R','H3','N4','M4B','M4D') and 80<m.bounding_box()[0]<110 and m.bounding_box()[1]>250):
  o=dict(a)
  if code=='R2R':
   m=m^box(86,110,255,310,49,74);o['id']='T1';o['title']='内盖孔位试片';save(shifted(m.rotate(down)),P/'check/T1.stl');read(P/'check/T1.stl')
  bench.append(o);bm.append(m)
for z in [30,60]:
 m=read(P/'check/J1.stl').rotate((0,90,0)).translate((64,298,z));bm.append(m)
 bench.append(dict(id='J1',unit='rear',group='rear',color='white',title='68 mm 试棒（非承重）',move=[0,0,0]))
assert len(bench)==11 and all((a^b).volume()<.001 for a,b in itertools.combinations(bm,2)),[o['id'] for o in bench]
for o,m in zip(bench,bm):
 v,f=mesh(m);o['v']=(v-[98,280,0]).round(4).tolist();o['f']=f.tolist()
(P/'bench.json').write_text(json.dumps(bench,separators=(',',':'),ensure_ascii=False))
print('M4 bench: 5 prints + 6 fasteners OK')
