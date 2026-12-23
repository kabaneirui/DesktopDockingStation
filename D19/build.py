"""D19/C mechanical dry fit (mm). Run python build.py with numpy + manifold3d 4.
X right, Y toward wall (0..300), Z up. S1 and S2 reuse the D09 print meshes.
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
 a['n']=n/length[:,None];dest.write_bytes(struct.pack('<80sI',b'D19 C fit | mm',len(f))+a.tobytes())
def read(dest):
 a=np.frombuffer(dest.read_bytes()[84:],dtype=fmt)['t'];v,f=np.unique(a.reshape(-1,3),axis=0,return_inverse=True);f=f.reshape(-1,3).astype(np.uint32);e=Counter((int(t[j]),int(t[(j+1)%3])) for t in f for j in range(3));assert all(c==e[(b,a)]==1 for (a,b),c in e.items()),dest
 m=M(mf.Mesh(v,f));assert m.status()==mf.Error.NoError and m.volume()>0 and len(m.decompose())==1,dest
 return m
front=(90,0,0);side=(0,-90,0);flat=(0,0,0);down=(180,0,0)
def put(code,title,m,color,group,move,rot=flat,real=True):
 assert m.status()==mf.Error.NoError and not m.is_empty(),code
 if real:
  dest=st/(code+'.stl');p=shifted(m.rotate((0,0,rot[2])).rotate((rot[0],0,0)) if code.startswith("A") else m.rotate(rot))
  if code not in bom:
   if code not in ('S1','S2'):save(p,dest)
   r=read(dest);dims=r.bounding_box()[3:];assert max(dims[:2])<=248.01 and max(dims)<=250.01,(code,dims);bom[code]=[title,0,color,' × '.join(f'{x:g}' for x in dims),round(r.volume()/1000,1)]
  else:
   r=read(dest);assert abs(r.volume()-p.volume())<.04,code
   # Repeated identifiers must really be the same print, up to a rigid rotation.
   assert (p-r).volume()<.05,(code,(p-r).volume())
  bom[code][1]+=1
 objects.append((code,m));v,f=mesh(m);data.append(dict(id=code,title=title,color=color,group=group,move=move,v=v.astype(float).round(4).tolist(),f=f.tolist()))
# Back. Removable top panels register on the forward aluminum tube.
WALL=1.5
TOE_WIDTH=550; POST_WIDTH=45; POST_OPENING=80
def along(a,b,y,z,r):return M.cylinder(b-a,r,r,48).rotate((0,90,0)).translate((a,y,z))
def beam(code,L,y,z,group):
 h=L/2
 rail=along(-h,h,y,z,6)-along(-h-1,h+1,y,z,6-WALL)
 put(code,f'圆管 {L} × Ø12 × 1.5',rail,'alu',group,(0,0,0),real=False)
def trough(a,b,y,base):
 return along(a,b,y,base+6.3,6.3)+box(a,b,y-6.3,y+6.3,base+6.3,base+18)
for y in (95,190):beam('R0',988,y,54,'rear')
beam('F0',750,69,78.5,'frame')
beam('F10',750,69,35,'frame')
# A continuous desk foot keeps both saddles aligned. No load on the monitor feet.
mid=box(-17,17,82,203,0,5)
for y,side_y in [(85,137),(180,148)]:
 mid+=box(-17,17,y-3,y+23,0,59)-trough(-18,18,y+10,48)
 mid+=hull([(x,v,z) for x in [-17,17] for v,z in [(y+10,3),(side_y,3),(y+10,43)]])
put('R4','后双梁中撑（一体双鞍）',mid,'white','rear',(0,0,-38),side)
for s,k in [(-1,'L'),(1,'R')]:
 wing=box(495,500,81,300,0,64)+box(478,496,81,300,0,4)
 for y in (95,190):wing+=box(478,496,y-13,y+13,0,59)-trough(477,497,y,48)
 put('R1'+k,'后侧支座 '+k,flip(wing,s),'white','rear',(s*50,0,0),(0,90*s,0))
 for i,(a,b) in enumerate([(.4,247.5),(248.3,494.5)]):
  lid=box(a,b,81,300,60,64)
  if not i:lid-=box(-1,POST_OPENING/2,210,301,59,65)
  # Finger notch and cable exit at back edge.
  u=155 if i==0 else 315
  lid-=box(u-17,u+17,284,302,59,65)+cyl(u,284,59,17,6)
  for x in (a+30,b-55):
   for y in (85.6,101.4):lid+=box(x,x+25,y,y+3,53,61)
   if x>b-60 or i:lid+=box(x,x+5,201,293,48,61)
  put('R'+str(i+2)+k,('内' if not i else '外')+'展示盖 '+k,flip(lid,s),'white','lid',(s*(18+18*i),20,95+20*i),down)
# 3-part fascia spanning 660 mm, side frame and bridge across lid joints.
put('F1','中置顶梁',box(-124,124,12,81,84.5,90),'white','frame',(0,0,64))
put('F2','副屏托底',box(-124,124,12,80,0,5.5),'white','frame',(0,0,-28))
for s,k in [(-1,'L'),(1,'R')]:
 cap=box(124.4,306,12,81,84.5,90);bottom=box(124.4,306,12,22,0,5.5)+box(124.4,148,21,80,0,5.5)
 put('F3','外顶梁',flip(cap,s),'white','frame',(s*24,0,64))
 put('F4'+k,'前底边 '+k,flip(bottom,s),'white','frame',(s*24,0,-28))
 for z in [5.5]:
  put('F5','接缝桥片',flip(box(103,146,58,80,z,z+4),s),'white','frame',(s*12,0,30 if z>50 else -12))
 for j,x in enumerate([125,180,294]):
  w=(5,10,12)[j]
  rib=box(x,x+w,18.5,22,5.5,84.5)+box(x,x+w,21,81,29,84.5)
  
  if j==2:rib+=box(x,x+w,22,81,0,84.5)
  rib+=box(x,x+w,54,81,25,30)
  rib-=along(x-1,x+w+1,69,35.3,6.3)
  rib-=trough(x-1,x+w+1,69,72.5)
  put('F'+str(6+j),['屏侧肋','分线肋','端落脚'][j],flip(rib,s),'white','frame',(s*24,0,0),side)
 # Outboard bearing, plus a removable, one-piece hood with integral saddle and foot.
 end=box(366,380,14,81,0,90)-along(365,381,69,35.3,6.3)-along(365,381,69,78.8,6.3)
 put('F11','音箱侧双孔座',flip(end,s),'white','frame',(0,0,0),side)
 a,b=306.4,365.6
 # constant X section, printable on either cheek. 8 mm registration; no press fit.
 cover=box(a,b,12,18,0,90)+box(a,b,17,80,84.5,90)+box(a,b,17,42,0,5)
 cover+=box(a,b,59,62.6,76.5,85)+box(a,b,75.4,79,76.5,85)
 # finger recess on the accessible face
 cover-=box(a-1,b+1,11,15,9,16)
 put('K1','双挡边提拉罩',flip(cover,s),'white','cover',(0,-102,10),side)
 # 6-degree infill between the speaker and upright.
 pts=[(x,y,z) for y in (21,76) for x in (380,380.6+tan(radians(6))*(y-14)) for z in (0,84.5)]
 put('F9'+k,'折面连接楔 '+k,flip(hull(pts),s),'white','frame',(s*44,0,0),(0,-90*s,0))
 # removable black plates, 0.5 mm tape between back and rib
 face=box(125.4,184.6,14,18,5.9,84.1)-(box(149,161,12,20,0,25)+hole(155,25,12,20,6))
 put('P1','键鼠出线面板',flip(face,s),'black','panels',(s*24,-49,0),front)
 if s<0:
  face=box(-305.6,-185.4,14,18,5.9,84.1)-(box(-273,-255,12,20,0,30)+hole(-264,30,12,20,9))
  put('P2','手柄出线面板',face,'black','panels',(-26,-54,0),front)
 else:put('P3','旋钮与按键预留板',box(185.4,305.6,14,18,5.9,84.1),'black','panels',(26,-54,0),front)
 # Speaker box printed back down. Local +Y is inward from grille.
 def loc(m):return flip(m.rotate((0,0,-6)).translate((380.6,14,0)),s)
 case=box(0,118,0,65,0,90)-box(4,114,-1,3.6,5,85)-box(5,113,3,12,6,84)-box(8,110,11,61,9,81)-hole(22,36,60,67,4)
 case=loc(case)^box(-500,500,-1,81,0,90)
 put('A1'+k,'音箱壳 '+k,case,'white','audio',(s*82,0,0),(-90,0,s*6))
 grille=box(4.4,113.6,.4,3.6,5.4,84.6)
 for j in range(-11,12):
  u=59+4.4*j;grille-=box(u-1.25,u+1.25,-1,5,11,79)
 put('A2','竖栅面罩',loc(grille),'black','audio',(s*88,-104,0),(90,0,s*6))
 put('A3','扬声器安装白板（未开孔）',loc(box(5.4,112.6,8,12,6.4,83.6)),'dark','audio',(s*84,-49,0),(90,0,s*6))
# Independent display drawer: corner locations from D09. Front lip at y=14.
def orient(m):return m.rotate((-90,0,0))
put('S1','裸屏前框',orient(read(st/'S1.stl')).translate((-124,14,84)),'black','screen',(0,-137,0),front)
carrier=box(-124,124,54.4,57.4,6,84)
for x in [-120,120]:
 for z in [20,70]:
  carrier-=hole(x,z,53,59,1.6)
  tab=read(st/'S2.stl').translate((-10,-5,0));tab=flip(tab,1 if x>0 else -1)
  put('S2','软垫限位压片',orient(tab).translate((x,22,z)),'black','screen',(0,-90,0),front if x>0 else (90,0,180))
  spacer=hole(x,z,24.4,54.4,2.5)-hole(x,z,24,55,1.35)
  put('S0','M2.5 隔柱 30 mm',spacer,'alu','screen',(0,-70,0),real=False)
for x in [-95,-70,-45,-20,5,30,55,80,105]:
 for z in (21,69):carrier-=box(x-6,x+6,53,59,z-2,z+2)
for x in [-65,0,65]:carrier-=box(x-23,x+23,53,59,30,60)
put('S3','副屏背托',carrier,'dark','screen',(0,-41,0),front)
put('LCD','裸屏示意 231 × 64.3 × 4.8',box(-115.5,115.5,16.2,21,12.85,77.15),'lcd','screen',(0,-112,0),real=False)
# Clips have a concave saddle, adhesive allowance 0.3. Print on side.
clip=box(-10,10,182,198,45,51)-along(-11,11,190,54,6.3)
clip+=box(-10,-7,182,198,29,46)+box(-10,6,182,198,29,32)+box(3,6,182,198,32,35)
for x in [-236,-155,-55,55,155]:put('C1','弧底吊线夹',clip.translate((x,0,0)),'dark','rear',(0,-10,-25),front)
# Short slice of actual hood and two trial bearings. Tube not included.
for name,m in [('K0-slice',cover^box(306,318.4,0,82,-1,91)),('J0-seat',box(0,12,56,81,23,84.5)-along(-1,13,69,35.3,6.3)-trough(-1,13,69,72.5))]:
 d=P/'check'/(name+'.stl');save(shifted(m.rotate(side)),d);read(d)
# Clearance volumes, never exported as printable components.
base=box(-POST_WIDTH/2,POST_WIDTH/2,228,271,0,15)
for s in [-1,1]:
 for x,y in [(TOE_WIDTH/2-12,38),(60,281)]:base+=hull([(u+12*cos(i*np.pi/32),v+12*sin(i*np.pi/32),z) for u,v in [(x*s,y),(0,253)] for i in range(64) for z in [0,15]])
put('BASE','脚尖总宽 550 · 脚形示意',base,'stand','stand',(0,0,0),real=False)
put('POST','中心立柱 45 · 纵深示意',box(-POST_WIDTH/2,POST_WIDTH/2,228,271,15,170),'stand','stand',(0,0,0),real=False)
put('FUTURE','未来收线净空 175 × 210 × 48',box(-425,-250,84,294,0,48),'reserve','reserve',(0,0,0),real=False)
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
# Ensure that the display module can slide out horizontally; none of its components moves rearward.
for name,m in objects:
 if name not in ('S0','S1','S2','S3','LCD'): continue
 path=(m+m.translate((0,-90,0))).hull()
 for a,n in objects:
  if a not in ('S0','S1','S2','S3','LCD'):assert (path^n).volume()<.001,(name,a)
print('alternate 574 mm footprint and bare cassette sweep: OK')

# Both front rails can be introduced laterally before fitting audio boxes and wedges.
for code,z in [('F0',78.5),('F10',35)]:
 slide=along(-1140,375,69,z,6)
 for name,m in objects:
  if name not in (code,'F9L','A1L','A2','A3'):assert (slide^m).volume()<.001,(code,name)
# Test seating on each round rail with a slight downward perturbation.
for code,rail in objects:
 if code not in ('R0','F0','F10'):continue
 on=[name for name,obj in objects if obj is not rail and name!='FUTURE' and (obj^rail.translate((0,0,-.08))).volume()>.001]
 assert sorted(on)==sorted(['R4','R1L','R1R'] if code=='R0' else ['F6','F7','F8','F11']*2),on
print('4 round rails: 22 bearing contacts and front insertion OK')
# Illustrative routes; test piecewise linear sweeps with 0.4 mm radial allowance.
routes=[];cables=[]
for x,u in [(-264,-236),(-155,-155),(155,155)]:
 routes.append((2.2,[(x,-40,3),(x,-11,10),(x,15,18),(x,42,22),(u,75,22),(u,110,31),(u,162,38),(u,190,38),(u,215,36),(u,316,18)]))
for x in [-55,55]:
 routes.append((2.6,[(x,51,47),(x,66,46),(x,79,44),(x,89,42),(x,118,38),(x,190,38),(x,214,36),(x*2,260,24),(x*2.8,320,14)]))
for r,pts in routes:
 for a,b in zip(pts,pts[1:]):
  shell=M.cube((2*r+.8,)*3,True);sweep=(shell.translate(a)+shell.translate(b)).hull()
  cables.append(sweep)
  for name,m in objects:
   if any(min(i,j)<max(k,l) for i,j,k,l in zip(sweep.bounding_box()[3:],m.bounding_box()[3:],sweep.bounding_box(),m.bounding_box())):continue
   assert (m^sweep).volume()<.001,(name,a,b)
(P/'routes.json').write_text(json.dumps(routes));print('cable reference sweeps: OK')

# Exact sweeps of the constant-section rectangular components, NOT their convex hull over the hook opening.
for name,m in objects:
 if name!='K1':continue
 # Manifold extrusion products are axis-aligned in this part; construct swept union per block.
 sign=1 if m.bounding_box()[0]>0 else -1
 for step,(dz,dy,pre) in enumerate([(10,0,0),(0,102,10)]):
  path=M()
  for y,Y,z,Z in [(12,18,0,9),(15,18,9,16),(12,18,16,90),(17,80,84.5,90),(17,42,0,5),(59,62.6,76.5,85),(75.4,79,76.5,85)]:
   path+=flip(box(306.4,365.6,y-dy,Y,z+pre,Z+pre+dz),sign)
  assert (m.translate((0,0,pre))-path).volume()<.0001
  for title,n in objects+[('cable',c) for c in cables]+[('wide',wide)]:
   if n is m:continue
   assert (path^n).volume()<.001,(step,title)
print('both K1 hoods: +10 mm lift, then 102 mm forward sweep OK')
