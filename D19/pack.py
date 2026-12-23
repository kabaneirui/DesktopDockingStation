from pathlib import Path
import json,html,csv,zipfile
p=Path(__file__).resolve().parent
ref=(p.parent/'D18/page.in').read_text().splitlines();draw='\n'.join(ref[14:24]);draw=draw.replace("m=$('spread').value/100,flt=$('filter').value;", "u=+$('path').value,dz=Math.min(u/2,10),dy=Math.min(102,Math.max(0,u-20));$('step').textContent=u===123?'罩件已移走':u===0?'已装回':`上提 ${dz} mm　·　前移 ${dy} mm`;")
draw=draw[:draw.index('if(flt?')]+'''if(!display(o)||selected(o)&&u===123)return null;const moving=selected(o);return o.v.map(([x,y,z])=>{if(moving){z+=dz;y-=dy}if(near&&['F0','F10'].includes(o.id))x=Math.max(x,125);'''+draw[draw.index('let u=x*a'):]
draw=draw.replace('res?\'黄色',"$('reserve').checked?'黄色").replace('滑块调整拆解与比例','滑块调整取罩行程').replace('alu:[61,145,147]','alu:[85,149,151]')
s=(p/'page.in').read_text().replace('__CSS__',ref[1]).replace('__TABLE__',ref[12].replace('D18','D19')).replace('__POINTER__','c.onpointerdown='+ref[25].split('c.onpointerdown=')[1]+'\n</script></html>').replace('__DRAW__',draw).replace('__MODEL__',(p/'parts.json').read_text()).replace('__BOM__',(p/'bom.json').read_text()).replace('__GUIDE__',html.escape((p/'试装说明.txt').read_text()))
page=p.parent/'dock-19.html';page.write_text(s)
with (p/'清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','名称','数量','颜色','平放尺寸 mm']);
 for k,(title,n,c,d,v) in sorted(json.loads((p/'bom.json').read_text()).items()):w.writerow([k+'.stl',title,n,c,d])
with zipfile.ZipFile(p.parent/'D19-C.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in [page,*p.rglob('*')]:
  if f.is_file() and f.suffix in ('.stl','.csv','.html','.png','.txt') and not f.name.startswith('.'):z.write(f,f.relative_to(p.parent))
