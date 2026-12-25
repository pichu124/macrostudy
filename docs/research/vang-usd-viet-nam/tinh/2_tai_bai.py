"""Chọn vài bài mỗi tháng theo mục lục rồi tải. Ghi tai/bai/*.html, tai/chon.json"""
import re,json,subprocess
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
G=Path(__file__).resolve().parent.parent; (G/'tai/bai').mkdir(exist_ok=True)
C={'vang':defaultdict(list),'usd':defaultdict(list)}
for p in sorted((G/'tai/sm').glob('sitemaps-*.xml')):
    y,m,a=re.match(r'sitemaps-(\d+)-(\d+)-(\d+)',p.name).groups()
    for u in re.findall(r'<loc>([^<]+)</loc>',p.read_text(errors='replace')):
        s=u.split('/')[-1]
        if re.search(r'gia-usd|usd-tu-do|ty-gia-usd|gia-do-la|usd-cho-den',s): k='usd'
        elif re.search(r'gia-vang|vang-sjc|vang-mieng',s): k='vang'
        else: continue
        d=0 if re.search(r'hom-nay|the-gioi|chenh|sjc|tu-do|cho-den',s) else 8
        C[k][f'{y}-{int(m):02d}'].append((abs(int(a)-11)+d,u))
ch={k:{m:[u for _,u in sorted(v)[:5]] for m,v in x.items()} for k,x in C.items()}
json.dump(ch,open(G/'tai/chon.json','w'),indent=0)
U=[u for x in ch.values() for v in x.values() for u in v]
def f(u):
    p=G/'tai/bai'/u.split('/')[-1]
    if not p.exists() or p.stat().st_size<5000: subprocess.run(['curl','-sSL','--compressed','-m','30','-o',str(p),u],capture_output=True)
    return p.exists()
import time; t=time.time(); n=0
with ThreadPoolExecutor(6) as e: n=sum(e.map(f,U))
print(len(U),n,{k:len(x) for k,x in ch.items()},round(time.time()-t))
