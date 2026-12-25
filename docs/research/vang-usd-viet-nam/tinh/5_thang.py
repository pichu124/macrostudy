"""Gộp bài thành tháng: trung vị; ghi du-lieu/thang.csv và danh sách lệch để soi."""
import csv,statistics as st
from collections import defaultdict
from pathlib import Path
G=Path(__file__).resolve().parent.parent
rd=lambda n:list(csv.DictReader(open(G/f'du-lieu/{n}.csv')))
SUA={r['dia_chi']+r['cot']:r['gia_tri'] for r in rd('sua_tay')} if (G/'du-lieu/sua_tay.csv').exists() else {}
F=lambda r,k:(lambda v:float(v) if v else None)(SUA.get(r['dia_chi']+k,r[k]))
FX={r['ky']:float(r['vnd']) for r in csv.DictReader(open(G.parent/'tygia/du-lieu/thang.csv')) if r['vnd']}
M=defaultdict(lambda:defaultdict(list)); nd={}
for r in rd('bai_usd'):
    a,b,t=(F(r,k) for k in('tu_do_ban','ngan_hang_ban','trung_tam')); m=r['thang']
    if b: M[m]['nh'].append(b); nd[r['ngay']]=b
    if a: M[m]['td'].append(a)
    if t: M[m]['tt'].append(t)
    if a and b: M[m]['U'].append((a/b-1)*100)
    if b and t: M[m]['tran'].append((t,b,r['ngay']))
lech=[]
for r in rd('bai_vang'):
    s,n,g,c=(F(r,k) for k in('sjc_ban','nhan_ban','the_gioi_usd','chenh_bao_neu')); m=r['thang']
    fx=nd.get(r['ngay']) or (st.median(M[m]['nh']) if M[m]['nh'] else FX.get(m))
    if not (g and fx): continue
    q=g*37.5/31.1035*fx/1e6
    if s:
        d=s-q
        if c is not None and abs(d-c)>2: lech.append((r['ngay'],s,g,round(d,2),c,r['dia_chi'])) 
        else: M[m]['P'].append((s/q-1)*100); M[m]['Pt'].append(d); M[m]['g'].append(g); M[m]['kiem'].append(c is not None)
    if n: M[m]['Pn'].append((n/q-1)*100)
R=[]
for m in sorted(M):
    x=M[m]; f=lambda k:round(st.median(x[k]),3) if x[k] else ''
    R.append([m,f('P'),f('Pt'),f('Pn'),f('g'),f('U'),f('td'),f('nh'),f('tt'),len(x['P']),sum(x['kiem']),len(x['U']),round(max(x['P'])-min(x['P']),1) if x['P'] else ''])
csv.writer(open(G/'du-lieu/thang.csv','w')).writerows([['ky','P_pct','P_trieu','Pn_pct','the_gioi_usd','U_pct','tu_do','ngan_hang','trung_tam','n_vang','n_khop_bao','n_usd','rong_P']]+R)
if __name__=='__main__':
    print('lệch',len(lech)); [print(*l) for l in lech]
