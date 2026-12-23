"""Generic model-only build plates. Multiple build items share meshes. Coordinates in mm."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np,xml.etree.ElementTree as ET
p=Path(__file__).parent
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ct='''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'''
rel='''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'''
def export(name,placements):
 model=ET.Element('model',{'unit':'millimeter','xmlns':ns,'xml:lang':'zh-CN'});res=ET.SubElement(model,'resources');build=ET.SubElement(model,'build');defs={}
 for code,x,y in placements:
  if code not in defs:
   f=p/('check' if code=='J1' else 'STL')/(code+'.stl')
   dtype=np.dtype([('n','<f4',(3,)),('t','<f4',(3,3)),('a','<u2')]);a=np.frombuffer(f.read_bytes()[84:],dtype=dtype)['t'];v,t=np.unique(a.reshape(-1,3),axis=0,return_inverse=True);v=v.astype(float);v-=v.min(axis=0);oid=str(len(defs)+1);defs[code]=(oid,len(a))
   obj=ET.SubElement(res,'object',id=oid,type='model',name=code);mesh=ET.SubElement(obj,'mesh');vs=ET.SubElement(mesh,'vertices');ts=ET.SubElement(mesh,'triangles')
   for i,j,k in v:ET.SubElement(vs,'vertex',x=f'{i:.7f}',y=f'{j:.7f}',z=f'{k:.7f}')
   for i,j,k in t.reshape(-1,3):ET.SubElement(ts,'triangle',v1=str(i),v2=str(j),v3=str(k))
  ET.SubElement(build,'item',objectid=defs[code][0],transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
 dest=p/'plates'/(name+'.3mf')
 with ZipFile(dest,'w',ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml',ct);z.writestr('_rels/.rels',rel);z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
 with ZipFile(dest) as z:
  assert not z.testzip();tree=ET.fromstring(z.read('3D/3dmodel.model'));bounds=[];d={}
  for obj in tree.findall('.//{*}object'):
   vs=np.array([[float(v.get(dim)) for dim in 'xyz'] for v in obj.findall('.//{*}vertex')]);faces=np.array([[int(t.get(c)) for c in ('v1','v2','v3')] for t in obj.findall('.//{*}triangle')]);assert len(faces)==defs[obj.get('name')][1];tri=vs[faces];assert np.sum(np.cross(tri[:,0],tri[:,1])*tri[:,2])>0;d[obj.get('id')]=vs
  for item in tree.findall('.//{*}item'):
   v=d[item.get('objectid')]+np.fromstring(item.get('transform'),sep=' ')[9:];a,b=v.min(axis=0),v.max(axis=0);assert a[2]==0 and min(a[:2])>=10 and max(b)<=246,(a,b)
   for c,e in bounds:assert any((a[:2]-e[:2]>=8)|(c[:2]-b[:2]>=8)),(a,b,c,e)
   bounds.append((a,b))
  assert len(bounds)==len(placements);print(name,len(bounds),'items, bed and spacing OK')
export('01-Bench',[('F6',31,60),('F6',31,134),('P1',132,82),('J1',210,94),('J1',210,145)])
export('02-Front-add',[('F6',x,y) for x in [32,134] for y in [21,94]]+[('F11L',32,169),('F11R',134,169)])
export('03-Rear',[('R1L',21,18),('R4',99,67),('R1R',171,18)])
export('04-Extras',[('P2',22,79),('K1',152,90)])
