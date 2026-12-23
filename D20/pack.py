from pathlib import Path
import json,html,csv,zipfile,collections
p=Path(__file__).resolve().parent
ref=(p.parent/'D18/page.in').read_text().splitlines();draw='\n'.join(ref[14:24]);draw=draw.replace(",flt=$('filter').value",'')
draw=draw[:draw.index('if(flt?')]+'''if(!shown(o))return null;let move=o.move;if(D===bench){move=o.id==='P1'?[0,-75,0]:o.id==='M3'?[0,-100,0]:o.id==='N3'?[-20,0,0]:[0,0,0]}else if(o.unit.startsWith('audio'))move=[o.unit.endsWith('L')?-60:60,0,0];else if(o.unit==='screen')move=[0,-115,0];else if(o.group==='lid')move=[0,0,70];else if(o.id==='K1')move=[0,-85,10];else if(['front','rear'].includes(o.unit))move=[0,0,0];return o.v.map(([x,y,z])=>{x+=m*move[0];y+=m*move[1];z+=m*move[2];'''+draw[draw.index('let u=x*a'):]
draw=draw.replace('res?\'黄色',"D===full&&$('reserve').checked?'黄色").replace('B[obj.id][1]', 'parts()[obj.id]')
bom=json.loads((p/'bom.json').read_text());bom['J1']=['短试棒（不承重）',2,'white','12 × 12 × 68',0]
s=(p/'page.in').read_text().replace('__CSS__',ref[1]).replace('__POINTER__','c.onpointerdown='+ref[25].split('c.onpointerdown=')[1]+'\n</script></html>').replace('__DRAW__',draw).replace('__MODEL__',(p/'parts.json').read_text()).replace('__BENCH__',(p/'bench.json').read_text()).replace('__BOM__',json.dumps(bom,ensure_ascii=False)).replace('__GUIDE__',html.escape((p/'试装说明.txt').read_text()))
page=p.parent/'dock-20.html';page.write_text(s)
with (p/'清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','名称','整机数量','颜色','平放尺寸 mm']);
 for k,(title,n,c,d,v) in sorted(bom.items()):w.writerow([k+'.stl',title,n if k!='J1' else '0（仅首盘试打 2）',c,d])
for name,small in [('D20-C',False),('D20-Start',True)]:
 with zipfile.ZipFile(p.parent/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
  for f in [page,*p.rglob('*')]:
   if not f.is_file() or f.suffix not in ('.3mf','.stl','.csv','.html','.png','.txt') or f.name.startswith('.'):continue
   if small and f.suffix!='.3mf' and f.name not in ['T0.stl','F6.stl','J1.stl','P1.stl','P2.stl','K1.stl','F11L.stl','F11R.stl','R4.stl','R1L.stl','R1R.stl','试装说明.txt','jig.png','bench.png','frame.png']:continue
   z.write(f,f.relative_to(p.parent))
 with zipfile.ZipFile(p.parent/(name+'.zip')) as z:
  assert z.testzip() is None;print(name,len(z.namelist()),'files OK')
