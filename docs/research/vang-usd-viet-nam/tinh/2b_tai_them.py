"""Tải thêm bài USD cho tháng mới có dưới 2 bài đọc được giá tự do; thêm vào tai/chon.json. Chọn theo chỗ thiếu, không theo giá trị."""
import re,json,csv,subprocess
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
G=Path(__file__).resolve().parent.parent
T={r['ky']:r for r in csv.DictReader(open(G/'du-lieu/thang.csv'))}; ch=json.load(open(G/'tai/chon.json')); C=defaultdict(list)
for p in (G/'tai/sm').glob('sitemaps-*.xml'):
    y,m,a=re.match(r'sitemaps-(\d+)-(\d+)-(\d+)',p.name).groups(); k=f'{y}-{int(m):02d}'
    if k in T and int(T[k]['n_usd'])>=2: continue
    for u in re.findall(r'<loc>([^<]+)</loc>',p.read_text(errors='replace')):
        s=u.split('/')[-1]
        if re.search(r'usd|do-la|ty-gia|ngoai-te',s) and not re.search(r'trieu-usd|ti-usd|ty-usd|usd-ounce',s) and u not in ch['usd'].get(k,[]): C[k].append((0 if re.search('tu-do|cho-den|gia-usd',s) else 1,abs(int(a)-11),u))
new=[]
for k,v in C.items():
    n=[u for *_,u in sorted(v)[:10]]; ch['usd'].setdefault(k,[]).extend(n); new+=n
def f(u):
    p=G/'tai/bai'/u.split('/')[-1]
    if not p.exists(): subprocess.run(['curl','-sSL','--compressed','-m','30','-o',str(p),u],capture_output=True)
    return p.exists()
with ThreadPoolExecutor(6) as e: n=sum(e.map(f,new))
json.dump(ch,open(G/'tai/chon.json','w'),indent=0); print(len(C),len(new),n)
