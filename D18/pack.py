from pathlib import Path
import json,html,csv,zipfile
p=Path(__file__).resolve().parent
s=(p/'page.in').read_text().replace('__MODEL__',(p/'parts.json').read_text()).replace('__BOM__',(p/'bom.json').read_text()).replace('__GUIDE__',html.escape((p/'试装说明.txt').read_text()))
page=p.parent/'dock-18.html';page.write_text(s)
with (p/'清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','名称','数量','颜色','平放尺寸 mm']);
 for k,(title,n,c,d,v) in sorted(json.loads((p/'bom.json').read_text()).items()):w.writerow([k+'.stl',title,n,c,d])
(p/'铝管下料单.txt').write_text('D18 · 试装设计尺寸，先试 T2 槽样、T3 穿孔并核实脚架再下料。单位 mm\n铝合金矩形空心管，外尺寸 20 × 10，壁厚 1.5；两端垂直切平、去毛刺、不打孔。\nR0：888 (+0 / −0.5) × 2 根\nF0 上梁、F10 下梁：650 (±0.5) 各 1 根\n成品净长 3076，锯缝另计；3 米原料不足。\n')
with zipfile.ZipFile(p.parent/'D18-B.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in [page,*p.rglob('*')]:
  if f.is_file() and f.suffix not in ('.pyc','.in','.py','.json') and not f.name.startswith('.'):z.write(f,f.relative_to(p.parent))
