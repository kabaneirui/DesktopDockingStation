from pathlib import Path
import json,html,csv,zipfile,collections
p=Path(__file__).resolve().parent
ref=(p.parent/'D18/page.in').read_text().splitlines();draw='\n'.join(ref[14:24]);draw=draw.replace(",flt=$('filter').value",'')
draw=draw[:draw.index('if(flt?')]+'''if(!shown(o))return null;let move=o.move;if(D===bench){move=o.id==='H3'?[0,33,0]:o.id==='M4B'?[0,55,0]:o.id==='M4D'?[0,0,48]:o.id==='T1'?[0,0,25]:o.id==='N4'?[-30,0,0]:[0,0,0]}else if(o.unit.startsWith('deck'))move=o.id==='M4D'?[0,0,98]:[0,0,70];else if(o.unit==='rear'&&o.id.startsWith('H'))move=[0,35,0];else if(o.id==='M4B')move=[0,55,0];else if(o.unit.startsWith('audio'))move=[o.unit.endsWith('L')?-60:60,0,0];else if(o.unit==='screen')move=[0,-115,0];else if(o.group==='lid')move=[0,0,70];else if(o.id==='K1')move=[0,-85,10];else if(['front','rear'].includes(o.unit))move=[0,0,0];return o.v.map(([x,y,z])=>{x+=m*move[0];y+=m*move[1];z+=m*move[2];'''+draw[draw.index('let u=x*a'):]
draw=draw.replace('res?\'黄色',"D===full&&$('reserve').checked?'黄色").replace('B[obj.id][1]', 'parts()[obj.id]')
bom=json.loads((p/'bom.json').read_text());bom['J1']=['短试棒（不承重）',2,'white','12 × 12 × 68',0]
bom['T1']=['内盖孔位试片',1,'white','24 × 55 × 6',0]
plan=json.loads((p/'plan.json').read_text());areas=json.loads((p/'areas.json').read_text())
plates=''.join(f'<p><a href="D21/plates/{name}.3mf">{name}</a>　'+ ' · '.join(f'{k} × {n}' for k,n in pieces.items())+'</p>' for name,pieces in plan.items())
rows=''.join(f'<tr><td>{k}</td><td>{bom[k][1]}</td><td>{a:g}</td><td>{a*bom[k][1]:g}</td></tr>' for k,a in areas.items())
s=(p/'page.in').read_text().replace('__CSS__',ref[1]).replace('__POINTER__','c.onpointerdown='+ref[25].split('c.onpointerdown=')[1]+'\n</script></html>').replace('__DRAW__',draw).replace('__MODEL__',(p/'parts.json').read_text()).replace('__BENCH__',(p/'bench.json').read_text()).replace('__BOM__',json.dumps(bom,ensure_ascii=False)).replace('__GUIDE__',html.escape((p/'试装说明.txt').read_text()))
s=s.replace('__PLATES__',plates).replace('__AREAS__',rows).replace('__TOTAL__',str(round(sum(a*bom[k][1] for k,a in areas.items()))))
page=p.parent/'dock-21.html';page.write_text(s)
with (p/'清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','名称','整机数量','颜色','平放尺寸 mm']);
 for k,(title,n,c,d,v) in sorted(bom.items()):w.writerow([k+'.stl',title,n if k not in ['J1','T1'] else f'0（仅首盘试打 {n}）',c,d])
for name,small in [('D21-C',False),('D21-Start',True)]:
 with zipfile.ZipFile(p.parent/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
  for f in [page,*p.rglob('*')]:
   if not f.is_file() or f.suffix not in ('.3mf','.stl','.csv','.html','.png','.txt','.pdf') or f.name.startswith('.'):continue
   if small and f.name not in ['01-Bench.3mf','B3R.stl','H3.stl','T1.stl','J1.stl','试装说明.txt','jig.png','bench.png','D21-footprint.pdf']:continue
   z.write(f,f.relative_to(p.parent))
 with zipfile.ZipFile(p.parent/(name+'.zip')) as z:
  assert z.testzip() is None;print(name,len(z.namelist()),'files OK')
