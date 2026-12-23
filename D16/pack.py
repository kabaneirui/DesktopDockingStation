from pathlib import Path
import json,html,csv,zipfile
p=Path(__file__).resolve().parent
s=(p/'page.in').read_text().replace('__MODEL__',(p/'parts.json').read_text()).replace('__BOM__',(p/'bom.json').read_text()).replace('__GUIDE__',html.escape((p/'试装说明.txt').read_text()))
page=p.parent/'dock-16.html';page.write_text(s)
with (p/'清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','名称','数量','颜色','平放尺寸 mm']);
 for k,(title,n,c,d,v) in sorted(json.loads((p/'bom.json').read_text()).items()):w.writerow([k+'.stl',title,n,c,d])
with zipfile.ZipFile(p.parent/'D16-B.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in [page,*p.rglob('*')]:
  if f.is_file() and f.suffix not in ('.pyc','.in','.py','.json') and not f.name.startswith('.'):z.write(f,f.relative_to(p.parent))
