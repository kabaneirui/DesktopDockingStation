"""Run Blender in background with --python study.py -- A B C D. Visual study, not a load-rated assembly."""
import bpy as b,sys,math,os
from math import sin,cos,pi,sqrt,radians
from mathutils import Vector
from pathlib import Path
P=Path(__file__).parent
args=sys.argv[sys.argv.index('--')+1:];test='test' in args

def mat(c,metal=0,rough=.42,emit=0,img=None):
 m=b.data.materials.new(c);m.use_nodes=True;nodes=m.node_tree.nodes;s=nodes.get('Principled BSDF');rgb=tuple((q/255)**2.2 for q in bytes.fromhex(c))+(1,);s.inputs['Base Color'].default_value=rgb;s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough;s.inputs['Emission Color'].default_value=rgb;s.inputs['Emission Strength'].default_value=emit
 if img:
  tex=nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str(P/img));m.node_tree.links.new(tex.outputs[0],s.inputs['Emission Color']);s.inputs['Base Color'].default_value=(.002,.003,.005,1)
 return m

def finish(n,m,r=0,rot=(0,0,0),name='Part'):
 n.name=name;n.data.materials.append(m);n.rotation_euler=rot
 if r:
  mod=n.modifiers.new('Edge','BEVEL');mod.width=r;mod.segments=4;mod.harden_normals=True
  mod=n.modifiers.new('Normals','WEIGHTED_NORMAL')
 return n

def cube(p,d,m,r=0,rot=(0,0,0),name='Part'):
 b.ops.mesh.primitive_cube_add(size=1,location=p);n=b.context.object
 for v in n.data.vertices:v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
 return finish(n,m,r,rot,name)

def cyl(p,r,h,m,edge=0,rot=(0,0,0),N=40):
 b.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=p);return finish(b.context.object,m,edge,rot)

def egg(p,d,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=20,location=p);n=b.context.object;n.scale=d
 for f in n.data.polygons:f.use_smooth=True
 return finish(n,m)

def tube(points,m,r=2.1):
 q=b.data.curves.new('Run','CURVE');q.dimensions='3D';q.resolution_u=10;q.bevel_depth=r;q.bevel_resolution=3;q.use_fill_caps=True;sp=q.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for a,p in zip(sp.bezier_points,points):a.co=p;a.handle_left_type='AUTO';a.handle_right_type='AUTO'
 obj=b.data.objects.new('Cable',q);b.context.collection.objects.link(obj);q.materials.append(m)

def screen(w,h,center,m,R=0):
 verts=[];uv=[];faces=[]
 for i in range(81):
  x=w*(i/80-.5);y=sqrt(R*R-x*x)-R if R else 0
  for j in range(2):verts.append((x,y,h*(j-.5)));uv.append((i/80,j))
  if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
 me=b.data.meshes.new('Surface');me.from_pydata(verts,[],faces);ob=b.data.objects.new('LCD',me);b.context.collection.objects.link(ob);ob.location=center;layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 me.materials.append(m);return ob

def lamp(p,target,power,size,col):
 b.ops.object.light_add(type='AREA',location=p);n=b.context.object;n.rotation_euler=(Vector(target)-n.location).to_track_quat('-Z','Y').to_euler();n.data.energy=power*1000000;n.data.shape='DISK';n.data.size=size;n.data.color=col

def camera(p,target,lens):
 b.ops.object.camera_add(location=p);cam=b.context.object;sc.camera=cam;cam.data.lens=lens;cam.data.clip_end=16000;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()

def start():
 global sc,white,ink,charcoal,dark,metal,cyan,orange,gray,oak,wall,soft
 b.ops.wm.read_factory_settings(use_empty=True);sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=4 if test else 12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.render.resolution_percentage=50 if test else 100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.world=b.data.worlds.new('Studio');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.69,.8,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.48
 white=mat('EEECE4');ink=mat('10151B');charcoal=mat('2B343C');dark=mat('1A2027');metal=mat('A7B0B9',.68,.26);cyan=mat('62E6FF',0,.27,2.1);orange=mat('ED732D');gray=mat('586873',.25);oak=mat('CBA784');wall=mat('B6BFC1');soft=mat('8797A1');
 # Directional fine grain on the desk
 nt=oak.node_tree;tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.5;tex.inputs['Detail'].default_value=4;coord=nt.nodes.new('ShaderNodeTexCoord');vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,56,6);nt.links.new(coord.outputs['Generated'],vec.inputs[0]);nt.links.new(vec.outputs[0],tex.inputs['Vector']);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.43,.265,.14,1);ramp.color_ramp.elements[1].color=(.77,.60,.4,1);nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])

def render(name,w,h):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=str(P/(name+'.png'));b.ops.render.render(write_still=True)

def bot(x,y,h,accent):
 k=h/104;z=56
 def part(a,b,c,w,d,t,m,r):cube((x+a*k,y+b*k,z+c*k),(w*k,d*k,t*k),m,r*k)
 cyl((x,y,z+2*k),34*k,4*k,dark,1)
 for i in [-1,1]:
  part(i*12,0,12,17,24,16,accent,4);part(i*12,1,22,12,14,10,dark,3);part(i*25,0,37,11,17,23,accent,4)
 part(0,0,38,37,26,29,white,6);part(0,-14,40,15,2,4,ink,1);part(0,0,53,20,15,7,ink,2);part(0,0,73,53,39,36,accent,9);part(0,-17,72,45,10,25,ink,5)
 for i in [-1,1]:part(i*10,-22,73,5,2,9,cyan,1)
 part(13,0,96,2,2,11,dark,.5);egg((x+13*k,y,z+101*k),(3*k,)*3,accent)

def surface(mode):
 start();i='ABCD'.index(mode);body=[mat('E4E5E0'),white,mat('252A33'),mat('59666A',.45)][i];panel=[mat('CFD3CE'),dark,mat('151920'),mat('333D41',.38)][i];trim=[mat('B5BFC1',.45),metal,mat('527AB8',.4),orange][i];glow=[white,cyan,mat('596FFF',0,.28,4),mat('FF7926',0,.24,1.6)][i];slope=[0,6,6,4][i]
 cube((0,30,-13),(1200,600,26),oak,5);cube((0,465,420),(5200,25,2900),wall,4)
 # Front of the 300 mm body is y=0. Rear legs and both front toes are concealed.
 cube((0,251,164),(58,54,325),dark,7);cube((0,225,339),(56,74,60),ink,7)
 ob=screen(807,363.9,(0,181,394),ink,1500);ob.modifiers.new('Frame','SOLIDIFY').thickness=17
 screen(792,341,(0,180,398),mat('000000',emit=1.12,img='wall.jpg'),1500)
 cube((0,178,217),(22,2,2.4),metal,.6)
 for x in [-225,225]:cube((x,186,29),(449.5,226,54),body,5)
 cube((0,52,45),(899,58,84),body,5);cube((0,48,87),(898,56,6),body,2.8);cube((0,9,5),(894,18,8),body,3)
 if i==2:
  cube((0,-.4,6),(886,2,2.7),glow,1);lamp((0,-6,14),(0,-85,0),1.7,550,(.16,.23,1))
 if i==3:
  for x in (-403,-120,120,403):cube((x,46,90),(15,56,3),trim,1)
 # Group of front modules tilted back by 15 degrees
 theta=-radians(15);T=pi/2
 def pos(x,z,dep):return (x,10.6+sin(-theta)*z-cos(theta)*dep,45+cos(theta)*z+sin(-theta)*dep)
 def tile(x,z,w,h,d,m,r=1,depth=0):return cube(pos(x,z,depth),(w,d,h),m,r,(theta,0,0))
 for x,w in [(-257.5,145),(-155,60),(0,250),(155,60),(257.5,145)]:tile(x,0,w-1.5,80,12,panel,2,-5)
 for x in [-155,155]:
  tile(x,-23,17,34,4,ink,1.9,1);tile(x,-14,8,5,3,trim,1,3)
 tile(0,0,248,78,5,ink,2,2);ob=screen(217,54.25,pos(0,0,5),mat('000000',emit=2.8,img='lcd.png'));ob.rotation_euler.x=theta
 tile(-257,0,117,48,4,gray if i==1 else body if i!=3 else dark,2,2);tile(-263,-7,72,9,5,ink,2,4);tile(-219,12,16,2.3,2,glow,.7,5)
 for x in [206,233,260]:
  tile(x,0,23,24,7,ink,2,2);tile(x,0,20,20,6,trim if x==206 else gray,2,6);tile(x,0,7,1.5,2,white,.6,9)
 for r,y,d,m in [(23,2,4,ink),(20,7,10,trim),(17.8,12,3,dark)]:cyl(pos(302,0,y),r,d,m,1,(T+theta,0,0))
 tile(302,12,2,7,2,glow,.6,14)
 for sign in [-1,1]:
  ang=-sign*radians(slope);center=Vector((sign*389.6,10.6+60*sin(-radians(slope)),45));q=b.data.objects.new('Wing',None);b.context.collection.objects.link(q);q.location=center;q.rotation_euler=(theta,0,ang)
  def wing(o):o.parent=q
  wing(cube((0,9,0),(119,22,81),body,3));wing(cube((0,-3,0),(111,5,74),ink,2));wing(cyl((0,-6,0),32,2,charcoal,1,(T,0,0)))
  for j in range(-14,15):wing(cube((j*3.68,-7,0),(1.7,2.4,69),gray if i!=0 else soft,.65))
  if i==3:
   for u in [-49,49]:
    for v in [-29,29]:wing(cyl((u,-9,v),3,3,trim,.3,(T,0,0),6))
   for x in [130,180,330,437]:tile(sign*x,0,4,72,4,trim,1,4)
  if i==2:wing(cube((0,-7,35),(102,2,1.8),glow,.5))
 bot(-246,110,107,orange);bot(247,110,91,gray)
 cube((-36,-141,1.2),(777,234,2.4),mat('39434F'),1);cube((-90,-129,10),(386,134,17),ink,5)
 for row in range(6):
  for j in range(20):
   if row==5 and 4<=j<11:continue
   cube((-270+j*19,-78-row*19,21),(17.5,17.5,11),orange if j+row==0 else (soft if 0<row<5 and 1<=j<14 else gray),2.4)
 cube((-137,-173,21),(131,17.5,11),soft,2.4)
 egg((244,-145,15),(34,56,21),dark);cube((244,-121,34),(5,16,6),gray,2);tube([(-155,-1,22),(-155,-30,4),(-122,-48,4),(-111,-64,9)],ink,2.5);tube([(155,0,20),(166,-34,5),(218,-54,5),(244,-91,16)],ink,2.4)
 # Gamepad, two sticks and controls
 x=-393;y=-122
 cube((x,y,29),(136,67,40),dark,18)
 for sign in [-1,1]:
  egg((x+sign*56,y-21,22),(21,51,21),dark).rotation_euler.z=sign*.21
 for a,v in [(-43,8),(20,-14)]:cyl((x+a,y+v,51),12,9,ink,2);cyl((x+a,y+v,56),9,4,gray,1)
 for u,v,m in [(45,14,orange),(34,4,gray),(45,-6,white),(56,4,cyan)]:cyl((x+u,y+v,48),4,6,m,1)
 for w,h in [(18,6),(6,18)]:cube((x-19,y-13,49),(w,h,4),gray,1)
 tube([(-263,2,32),(-277,-27,6),(-375,-50,5),(-393,-89,27)],ink,2.3)
 lamp((-600,-430,1070),(0,0,70),14,740,(1,.91,.82));lamp((750,100,800),(0,0,80),8,610,(.76,.86,1));lamp((-70,230,730),(0,420,210),5.5,760,(1,.93,.84));camera((346,-1860,783),(0,0,264),56)
 render(mode,1560,940)
 camera((285,-1420,435),(0,0,79),51);render(mode+"-detail",1560,566)
for k in args:
 if k in ['A','B','C','D']:surface(k)

def under():
 start();steel=mat('374452',.42);mist=mat('CBD4DC',.32);blue=mat('2582CE');mint=mat('25B5A6');strap=mat('768391');rubber=mat('24292D');amber=mat('EC9B38');red=mat('DF581B',emit=.45)
 cube((0,550,-350),(5000,32,3200),wall);cube((0,0,-740),(5000,5000,30),soft)
 # Two open wire trays, 1000 x 200 x 150 envelope. Back = +Y.
 for y,d in [(35,110),(-60,60)]:
  for yy in [y-d/2-2,y+d/2+2]:
   for z in [-143,-103]:cube((0,yy,z),(984,4,6),steel,1.6)
  for yy in range(int(y-d/2)+9,int(y+d/2),16):cube((0,yy,-141),(980,3.5,4),steel,1.6)
  for x in range(-480,481,30):
   cube((x,y,-146),(4,d+8,5),steel,1.8)
   for yy in [y-d/2-2,y+d/2+2]:cube((x,yy,-124),(4,4,46),steel,1.8)
 for x in [-486,486]:
  cube((x,0,-147),(25,196,6),steel,2);cube((x,95,-74),(25,6,146),steel,2);cube((x,0,-4),(25,196,8),steel,2)
  for y in [-65,65]:cyl((x,y,-9),5,3,metal,.6)
  # Front ear supports basket and carries removable fascia
  cube((x,-95,-76),(25,6,144),steel,2)
 # Equipment is illustrative, no mains wiring modifications
 for i,x in enumerate([-307.5,27.5]):
  cube((x,26,-121),(294,53,35),white,7);cube((x-123,26,-102),(23,27,4),gray,2);cube((x-123,30,-99),(12,3,2),red,1)
  for j in range(5):
   u=x-80+j*49
   for a in [-1,1]:
    cube((u+a*7,32,-103),(2.6,7,1.3),dark,.6);cube((u+a*6,18,-103),(2.6,7,1.3),dark,.6,(0,0,a*.48))
   cube((u,24,-103),(2.5,6,1.3),dark,.5)
   if (i,j) in [(0,0),(0,3),(1,1),(1,4)]:
    cube((u,26,-86),(32,29,35),rubber,6);cyl((u,26,-65),5,12,ink,1.5);tube([(u,26,-63),(u,34,-47),(u-14,67,-46),(u-60,70,-75),(-458,70+i*10,-84-6*j),(-526,70+i*10,-88-j*6),(-542-j*5,70+i*10,0)],rubber,3.3)
  # Mains leads exit independently
  tube([(x-140,26,-121),(x-155,26,-121),(x-160,65,-118),(-482,78+i*8,-118),(-534,77+i*8,-130),(-550+i*10,72,-195),(-550+i*10,70,-460)],ink,4)
  for dx in [-104,91]:cube((x+dx,26,-102),(8,54,2.4),strap,1)
 for i,x in enumerate([265,405]):
  cube((x,26,-119),(109,59,40),rubber,6);cube((x,26,-99),(13,60,3),strap,1);cube((x+25,26,-98),(16,2,1),mint,.4)
  for j in [-1,1]:tube([(x+j*51,26,-119),(x+j*63,30,-119),(x+j*64,66,-118),(x+10,78,-100+i*10),(485,78,-75+i*11+j*4),(538+i*8,77,-75+i*10+j*4),(548+i*8+j*3,77,2)],ink,2.9)
 for i,m in enumerate([blue,mint,ink,gray,blue,ink,amber]):
  y=-83+i*7;z=-124+4*(i%3);tube([(-509,y+8,-17),(-511,y+8,-89),(-444,y,z),(-245,y,z+3),(0,y,z),(250,y,z+5),(475,y,z+4),(535,y,-118+i*5),(560+i*4,y,-200),(559+i*4,y,-435)],m,3.1)
 for x in [-400,-180,40,260,440]:
  cube((x,-61,-110),(13,56,6),strap,2)
  for y in [-87,-35]:cube((x,y,-124),(12,4,30),strap,1)
 lamp((-450,-520,920),(0,0,-95),16,780,(1,.92,.82));lamp((470,-280,420),(0,0,-80),7,490,(.79,.9,1));lamp((30,390,440),(0,0,-100),9,820,(.9,.95,1))
 camera((140,-910,1030),(0,0,-100),43);render('tray',1560,580)
 cube((0,-200,13),(1200,600,26),oak,4)
 for s in [-1,1]:cube((s*554,-184,-362),(58,80,724),white,5)
 panel=fascia(mist)
 for i in range(5):
  x=(i-2)*198
  obj=panel if i==0 else panel.copy()
  if i:b.context.collection.objects.link(obj)
  obj.rotation_euler.x=pi/2;obj.location=(x,-99,-99)
  for k in [-1,1]:
   cube((x+k*84,-102,-103),(4,2,21),steel,.9);cube((x+k*84,-102,-136),(4,2,13),steel,.9)
 lamp((0,-720,-350),(0,0,-100),6,720,(1,.95,.89));camera((230,-1530,-485),(0,-60,-76),43);render('installed',1560,610)
def fascia(m):
 # Flat-on-bed STL, mm; loop ties around the upper and lower edge rails, not cables.
 panel=cube((0,0,0),(196,86,3),m,1.2)
 def apply(obj):
  b.context.view_layer.objects.active=obj
  for mod in list(obj.modifiers): b.ops.object.modifier_apply(modifier=mod.name)
 apply(panel)
 for x,y,w,h in [(j*12,4,5,36) for j in range(-6,7)]+[(k*84,y,14,5) for k in (-1,1) for y in (6,-14,-31)]:
  tool=cube((x,y,0),(w,h,12),m,2.4);apply(tool)
  mod=panel.modifiers.new('slot','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool;apply(panel);b.data.objects.remove(tool,do_unlink=True)
 b.ops.object.select_all(action='DESELECT');panel.select_set(True);panel.location.z=1.5
 b.ops.wm.stl_export(filepath=str(P/'Face-196x86.stl'),export_selected_objects=True,forward_axis='Y',up_axis='Z')
 return panel
if 'U' in args:under()
