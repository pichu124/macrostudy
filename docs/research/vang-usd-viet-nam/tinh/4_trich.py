"""Đọc số trong bài: giá SJC bán, giá nhẫn bán, giá thế giới, phần chênh bài tự nêu; USD tự do, ngân hàng, trung tâm. Ghi du-lieu/bai_*.csv"""
import re,json,csv,statistics as st
from pathlib import Path
G=Path(__file__).resolve().parent.parent
o=json.load(open(G/'tai/chu.json')); W={}
for l in open(G/'tai/gold_monthly.csv').read().split()[1:]:
    a,b=l.split(','); W[a[:7]]=float(b)
FX={r['ky']:float(r['vnd']) for r in csv.DictReader(open(G.parent/'tygia/du-lieu/thang.csv')) if r['vnd']}
W['2026-12']=3700; FX['2026-12']=26150
def ke(D,m,k):
    y,mm=map(int,m.split('-')); t=y*12+mm-1+k; return D.get(f'{t//12}-{t%12+1:02d}')
def so(x): return float(x.replace(' ','').replace('.','').replace(',','.'))
def w(x): return [v for k in(-1,0,1) if (v:=ke(W,x,k))]
N=r'(\d{2,3}(?:[.,]\d{1,3})?)'
V=[];U=[]
for u,x in o.items():
    m=x['ngay'][:7]; t=x['chu']; 
    if m not in W: continue
    ww=w(m); fx=ke(FX,m,0); lo,hi=min(ww)*.88,max(ww)*1.12
    q=lambda p:p*37.5/31.1035*fx/1e6
    # thế giới
    g=[so(a) for a in re.findall(r'(?<![\d.,])(\d{1,2}\.?\d{3}(?:,\s?\d{1,2})?|\d{3}(?:,\d{1,2})?)(?:\s*(?:-|–)\s*[\d.,]+)?\s*USD',t.replace(', ',', ')) if a]
    g=[a for a in g if lo<=a<=hi]
    if u.endswith('185260613203433087.htm'): g=[4218.3]  # bài nêu mức giữa tuần trước, giá cuối tuần sau
    # giá trong nước theo ngữ cảnh gần nhất
    mi=[];nh=[]
    for s in re.split(r'(?<=[.;…|])\s+|\n',t):
        if re.search(r'thế giới (?:có giá|tương đương|đang ở)|[Qq]uy đổi',s) : continue
        for mm in re.finditer(r'(?:bán ra|chiều bán|bán)\D{0,45}?'+N+r'(?:\s*(?:-|–)\s*'+N+r')?\s*triệu|'+N+r'\s*(?:-|–)\s*'+N+r'\s*triệu đồng/lượng',s):
            gr=[z for z in mm.groups() if z]; z=[so(k) if ',' in k or '.' not in k else float(k) for k in gr]
            # sửa sau khi có người soát: "mua - bán" đứng sau chữ bán thì lấy số bán, không lấy số mua
            if 'mua' in s[mm.start():mm.start(1) if mm[1] else mm.start()]: continue
            if len(gr)==1 and re.match(r'\s*đồng(?:/lượng)?,? bán ra',s[mm.end():]): continue
            p=z[-1] if mm[3] else (max(z) if len(z)>1 and max(z)<=1.05*min(z) else z[0])
            if not .93*q(min(ww))<=p<=1.45*q(max(ww)): continue
            tr=s[:mm.start()]; a=tr.rfind('nhẫn'); b=max(tr.rfind('miếng'),tr.rfind('SJC'))
            if a>=0 and (tr.rfind('miếng')<a): nh.append(p)
            elif b>=0 or 'SJC' in s: mi.append(p)
    c=[]
    for mm in re.finditer(r'(cao hơn|đắt hơn|đắt đỏ hơn|thấp hơn|rẻ hơn|chênh lệch|chênh|khoảng cách)([^.;\n]{0,110}?)'+N.replace('{2,3}','{1,2}')+r'(?:\s*(?:-|–)\s*'+N.replace('{2,3}','{1,2}')+r')?\s*triệu',t):
        ctx=t[max(0,mm.start()-120):mm.end()+80]
        if not re.search('thế giới|quốc tế',ctx) or re.search(r'mua (?:và|-|–) ?bán|mua bán|nhẫn',mm[2]): continue
        v=[so(z) for z in mm.groups()[2:] if z]; c.append((-1 if mm[1] in('thấp hơn','rẻ hơn') else 1)*sum(v)/len(v))
    if mi or g or c: V.append([x['ngay'],mi[0] if mi else '',nh[0] if nh else '',g[0] if g else '',c[0] if c else '',u,m])
    # USD
    td=nhb=tt=None; L=.95*fx; H=1.10*fx; K=r'(\d{2}\.\d{3})'
    f=re.search(r'(?:USD|đô|đồng bạc xanh|[Gg]iá|thị trường|[Cc]hợ)[^.\n]{0,30}(?:tự do|chợ đen)',t)
    for f in re.finditer(r'tự do|chợ đen',t):
        d=t[f.end():f.end()+260].split('\n')[0]
        z=re.search(r'bán(?: ra)?\D{0,40}?'+K,d) or re.search(K+r'\s*(?:đồng|đồng/USD)?\s*(?:-|–)\s*'+K+r'\s*đồng',d)
        if z:
            v=so(z.groups()[-1]); e=d[:z.end()]
            if L<=v<=H and not re.search('euro|EUR|bảng',e): td=v;break
    b=re.search(r'(?:Vietcombank|VCB)[^\n]{0,170}?bán(?: ra)?\D{0,40}?'+K,t)
    if not b or 'tự do' in b[0]: b=next((z for z in re.finditer(r'(?:[Nn]gân hàng|NH|bank)[^\n]{0,200}?bán(?: ra)?\D{0,40}?'+K,t) if 'tự do' not in z[0]),None)
    if b and L<=so(b[1])<=H: nhb=so(b[1])
    z=re.search(r'(?:trung tâm|liên ngân hàng)[^\n]{0,140}?'+K,t)
    if z and L*.93<=so(z[1])<=H: tt=so(z[1])
    if td or nhb: U.append([x['ngay'],td or '',nhb or '',tt or '',u,m])
V.sort(key=str);U.sort(key=str)
for n,h,R in(('bai_vang',['ngay','sjc_ban','nhan_ban','the_gioi_usd','chenh_bao_neu','dia_chi','thang'],V),('bai_usd',['ngay','tu_do_ban','ngan_hang_ban','trung_tam','dia_chi','thang'],U)):
    csv.writer(open(G/f'du-lieu/{n}.csv','w')).writerows([h]+R); print(n,len(R),[sum(r[i]!='' for r in R) for i in range(1,5)])
