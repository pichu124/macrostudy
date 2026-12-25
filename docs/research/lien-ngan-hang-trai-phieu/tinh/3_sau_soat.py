"""Thêm sau khi soát (25/12/2026): bình quân lãi qua đêm nửa đầu 2025 và nửa đầu 2026, từ du-lieu/lien-ngan-hang.csv."""
import csv,json
from pathlib import Path
from statistics import mean
B=Path(__file__).resolve().parent.parent; k=json.loads((B/'ket-qua.json').read_text())
R=list(csv.DictReader(open(B/'du-lieu/lien-ngan-hang.csv')))
k['so']=[x for x in k['so'] if not x['id'].startswith('S_')]
for y in ('2025','2026'):
    v=[float(r['qua_dem']) for r in R if y+'-01'<=r['ngay'][:7]<=y+'-06' and r['qua_dem']]
    x=dict.fromkeys(k['so'][0]); x.update(id=f'S_qua_dem_nua_dau_{y}',gia_tri=round(mean(v),2),don_vi='%/năm',cach='Bình quân các số báo có ghi, lãi qua đêm; thưa và lệch về lúc căng; thêm sau khi soát',ky=f'1–6/{y}',n=len(v),dung_ket_noi=False)
    k['so'].append({a:b for a,b in x.items() if a in k['so'][0] or b is not None}); print(x['id'],x['gia_tri'],x['n'])
(B/'ket-qua.json').write_text(json.dumps(k,ensure_ascii=False,indent=1))
