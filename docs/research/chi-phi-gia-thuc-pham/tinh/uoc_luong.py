"""Mọi phép tính của thẻ 18 và 19. Chạy: python3 tinh/uoc_luong.py"""
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
B=Path(__file__).resolve().parent.parent; D=B/'du-lieu'; rng=np.random.default_rng(20261225)
so=[]
def ghi(id,v,dv,cach,ky,n,lo=None,hi=None,kieu=None,ghi_chu=None):
    r=dict(id=id,gia_tri=round(float(v),3),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=None if lo is None else dict(thap=round(float(lo),3),cao=round(float(hi),3),kieu=kieu),dung_ket_noi=False)
    if ghi_chu: r['ghi_chu']=ghi_chu
    so.append(r); print(id,r['gia_tri'],r['khong_chac'] and (r['khong_chac']['thap'],r['khong_chac']['cao']),'n',n)
P=lambda s:pd.PeriodIndex(s,freq='M')
def nw(y,X,L):
    XtX=np.linalg.inv(X.T@X); b=XtX@X.T@y; u=(y-X@b)[:,None]*X; S=u.T@u
    for l in range(1,L+1):
        G=u[l:].T@u[:-l]; S+=(1-l/(L+1))*(G+G.T)
    return b,XtX@S@XtX*len(y)/(len(y)-X.shape[1])
def tong(b,V,idx,k=1): w=np.zeros(len(b)); w[idx]=k; return w@b,1.645*np.sqrt(w@V@w)

# ---------- Q1 bão
d=pd.read_csv(D/'cpi_dia_phuong.csv'); d=d[d.loai=='tinh']
def bang(n): t=d[d.nhom==n].pivot_table(index='ky',columns='noi',values='mom_pct'); t.index=P(t.index); return t.reindex(pd.period_range('2020-09','2026-11',freq='M'))
TP=bang('thuc_pham'); GD=bang('giao_duc'); ten=list(TP.columns); print(ten)
def c(*k): r=[x for x in ten if any(y in x for y in k)]; assert len(r)==len(k),(k,r); return r
HN,HP,TN=['Hà Nội'],['Hải Phòng'],['Thái Nguyên']; HU,DN,KH,GL=['Huế'],['Đà Nẵng'],['Khánh Ho'],['Gia Lai']
E=[('2020_10','2020-10',c(*HU,*DN),c(*KH,*GL)),('2022_10','2022-10',c(*HU,*DN),[]),('2024_09','2024-09',c(*HN,*HP,*TN),[]),
   ('2025_10','2025-10',c(*HN,*TN),c(*HU,*DN,*KH,*GL)),('2025_11','2025-11',c(*HU,*DN,*KH,*GL),c(*HN,*TN))]
mo=[pd.Period(e[1],'M') for e in E]
def hs(T,t,bi,bo,a,b):
    w=T.loc[t+a:t+b] if b>=a else None
    if len(w)<b-a+1 or w.isna().any().any(): return np.nan
    con=[x for x in ten if x not in bi+bo]; return (w[bi].mean(axis=1)-w[con].mean(axis=1)).sum()
def gop(T,a,b,nhan,don):
    v=[hs(T,t,e[2],e[3],a,b) for e,t in zip(E,mo)]; gia=[]
    for e in E:
        g=[hs(T,t,e[2],e[3],a,b) for t in T.index if all(abs((t-m).n)>3 for m in mo) and t+a>=T.index[0] and t+b<=T.index[-1]]
        gia.append(np.array([x for x in g if x==x]))
    ok=[i for i in range(5) if v[i]==v[i]]; m=np.mean([v[i] for i in ok])
    R=np.mean([rng.choice(gia[i]-gia[i].mean(),10000) for i in ok],axis=0); q=np.quantile(abs(R),.9)
    nen=np.mean([gia[i].mean() for i in ok])
    ghi(nhan,m,'điểm %',don+f'; bình quân {len(ok)} đợt; khi không bão bình quân {nen:.2f}; xác suất tình cờ {np.mean(abs(R)>=abs(m)):.4f}','2020-09..2026-11',len(ok),m-q,m+q,'90%, xáo tháng không bão')
    return v
for b in range(4):
    v=gop(TP,0,b,f'p19_bao_cong_don_{b}',f'giá thực phẩm tỉnh bị bão trừ tỉnh không bị, cộng dồn tháng 0 tới {b}')
    for e,x in zip(E,v):
        if x==x: ghi(f'p19_bao_{e[0]}_{b}',x,'điểm %',f'đợt {e[0]}, cộng dồn tháng 0 tới {b}',e[1],1)
gop(TP,-2,-1,'p19_bao_gia_truoc','phép thử giả: hai tháng trước bão'); gop(GD,0,1,'p19_bao_gia_giao_duc','phép thử giả: nhóm giáo dục tháng 0 tới 1')
for b in(0,1): # bỏ từng đợt
    v=np.array([hs(TP,t,e[2],e[3],0,b) for e,t in zip(E,mo)]); L=[np.nanmean(np.delete(v,i)) for i in range(5)]
    ghi(f'p19_bao_bo_tung_dot_{b}',np.nanmean(v),'điểm %','thấp nhất, cao nhất khi bỏ từng đợt','2020-2025',np.isfinite(v).sum(),min(L),max(L),'bỏ từng đợt')

# ---------- chuỗi tháng cả nước
a=pd.read_csv(D/'cpi_an_uong_3_nhom.csv').pivot_table(index='ky',columns='nhom',values='mom_pct'); a.index=P(a.index)
g=pd.read_csv(D/'cpi_giao_thong_giao_duc.csv').pivot_table(index='ky',columns='nhom',values='mom_pct'); g.index=P(g.index)
r=pd.read_csv(D/'gao_thai_imf.csv').set_index('ky').usd_tan; r.index=P(r.index)
I=pd.period_range('2009-01','2026-11',freq='M'); M=pd.concat([a,g,(100*np.log(r).diff()).rename('gao')],axis=1).reindex(I)
TET={2009:'01-26',2010:'02-14',2011:'02-03',2012:'01-23',2013:'02-10',2014:'01-31',2015:'02-19',2016:'02-08',2017:'01-28',2018:'02-16',2019:'02-05',2020:'01-25',2021:'02-12',2022:'02-01',2023:'01-22',2024:'02-10',2025:'01-29',2026:'02-17'}
tet=pd.Series(0.,I)
for y,k in TET.items(): tet[pd.Period(f'{y}-{k[:2]}','M')]=1
def hq(y,cot,tu,den,L):
    X=pd.DataFrame(cot); X['tet']=tet; X['tet1']=tet.shift(1).fillna(0)
    for k in range(1,13): X[f't{k}']=(I.month==k)*1.
    Z=pd.concat([y.rename('y'),X],axis=1).loc[tu:den].dropna(); b,V=nw(Z.y.values,Z.drop(columns='y').values.astype(float),L); return b,V,len(Z),list(X.columns)
# ---------- Q2 gạo
def q2(nhan,tre,tu,den,them=0):
    cot={f'l{k}':M.gao.shift(k) for k in range(tre+1)}; cot.update({f'f{k}':M.gao.shift(-k) for k in range(1,them+1)})
    b,V,n,C=hq(M.luong_thuc,cot,tu,den,6)
    x,e=tong(b,V,[i for i,q in enumerate(C) if q[0]=='l'],10); 
    if them: 
        z,ez=tong(b,V,[i for i,q in enumerate(C) if q[0]=='f'],10); ghi(nhan,z,'% cho +10%','phép thử giả: gạo Thái ba tháng sau',f'{tu}..{den}',n,z-ez,z+ez,'90% Newey-West')
    else: ghi(nhan,x,'% cho +10%',f'lương thực trong CPI khi gạo Thái +10%, cộng dồn trễ 0-{tre}',f'{tu}..{den}',n,x-e,x+e,'90% Newey-West')
q2('p19_gao_6',6,'2009-11','2025-06'); q2('p19_gao_3',3,'2009-11','2025-06'); q2('p19_gao_9',9,'2009-11','2025-06')
q2('p19_gao_6_truoc2017',6,'2009-11','2016-12'); q2('p19_gao_6_tu2017',6,'2017-01','2025-06'); q2('p19_gao_gia_sau',6,'2009-11','2025-06',3)
# ---------- Q7 ăn ngoài
def q7(nhan,tu,gt=True,sau=0):
    f=M.thuc_pham; cot={f'u{k}':f.clip(lower=0).shift(k) for k in range(4)}; cot.update({f'd{k}':f.clip(upper=0).shift(k) for k in range(4)})
    if gt: cot.update({f'g{k}':M.giao_thong.shift(k) for k in range(4)})
    cot.update({f's{k}':f.shift(-k) for k in range(1,sau+1)})
    b,V,n,C=hq(M.an_ngoai,cot,tu,'2026-11',6); ix=lambda ch:[i for i,q in enumerate(C) if q[0]==ch and q[1:].isdigit()and len(q)==2 and not q.startswith('t')]
    if sau: x,e=tong(b,V,ix('s')); ghi(nhan+'_gia_sau',x,'% cho +1%','phép thử giả: thực phẩm hai tháng sau',tu+'..2026-11',n,x-e,x+e,'90% Newey-West'); return
    for ch,t in(('u','len'),('d','xuong'))+((('g','giao_thong'),) if gt else ()):
        x,e=tong(b,V,ix(ch)); ghi(f'{nhan}_{t}',x,'% cho 1%',f'ăn uống ngoài theo {t}, cộng dồn trễ 0-3',tu+'..2026-11',n,x-e,x+e,'90% Newey-West')
    w=np.zeros(len(b)); w[ix('u')]=1; w[ix('d')]=-1; x=w@b; e=1.645*np.sqrt(w@V@w); ghi(nhan+'_chenh',x,'% cho 1%','phần lên trừ phần xuống',tu+'..2026-11',n,x-e,x+e,'90% Newey-West')
q7('p18_anngoai','2009-11'); q7('p18_anngoai_2017','2017-01'); q7('p18_anngoai_khongxang','2009-11',False); q7('p18_anngoai','2009-11',True,2)
# ---------- Q5, Q6, Q8
c=pd.read_csv(D/'chi_phi_gia_ban_theo_quy.csv'); T=c.pivot_table(index='quy',columns='chi_tieu',values=['tang_pct','can_bang']); T.index=pd.PeriodIndex(T.index,freq='Q')
f=pd.read_csv(D/'gia_ban_le_xang_dau.csv',parse_dates=['ngay']).dropna(subset=['e5_dl','diesel_dl']).set_index('ngay'); f=f[['e5_dl','diesel_dl']].mean(axis=1)
f=f.reindex(pd.date_range(f.index[0],'2026-12-31')).ffill(); F=f.groupby(f.index.to_period('Q')).mean(); dF=100*np.log(F).diff()
cp,gb=T['can_bang','chi_phi'],T['can_bang','gia_ban']
def ols(y,X,L=2):
    Z=pd.concat([y.rename('y')]+[x.rename(str(i)) for i,x in enumerate(X)],axis=1).dropna(); b,V=nw(Z.y.values,np.c_[Z.drop(columns='y').values,np.ones(len(Z))],L); return b,V,len(Z)
k='2020Q2..2026Q3'
b,V,n=ols(cp,[dF,dF.shift(1)]); x,e=tong(b,V,[0,1],10); ghi('p18_xang_chiphi',x,'điểm cho +10%','số dư chi phí theo giá xăng dầu quý này và quý trước',k,n,x-e,x+e,'90% Newey-West')
b,V,n=ols(cp.diff(),[dF.diff(),dF.shift(1).diff()]); x,e=tong(b,V,[0,1],10); ghi('p18_xang_chiphi_hieu',x,'điểm cho +10%','như trên, hiệu quý so quý',k,n,x-e,x+e,'90% Newey-West')
b,V,n=ols(cp,[dF,dF.shift(1),dF.shift(-1)]); x,e=tong(b,V,[2],10); ghi('p18_xang_gia_sau',x,'điểm cho +10%','phép thử giả: giá xăng dầu quý sau',k,n,x-e,x+e,'90% Newey-West')
b,V,n=ols(gb.diff(),[cp.diff()]); x,e=tong(b,V,[0],10); ghi('p18_giaban_hieu',x,'điểm cho +10 điểm','số dư giá bán theo số dư chi phí, hiệu quý so quý',k,n,x-e,x+e,'90% Newey-West')
b,V,n=ols(gb,[cp]); x,e=tong(b,V,[0],10); ghi('p18_giaban_muc',x,'điểm cho +10 điểm','như trên, theo mức',k,n,x-e,x+e,'90% Newey-West')
b,V,n=ols(gb.diff(),[cp.diff(),cp.diff().shift(-1)]); x,e=tong(b,V,[1],10); ghi('p18_giaban_gia_sau',x,'điểm cho +10 điểm','phép thử giả: chi phí quý sau',k,n,x-e,x+e,'90% Newey-West')
ti=T['tang_pct','gia_ban']/T['tang_pct','chi_phi']*100; ghi('p18_ti_le_tang_gia',ti.mean(),'%','tỷ lệ báo giá bán tăng chia tỷ lệ báo chi phí tăng, bình quân các quý',k,len(ti),ti.min(),ti.max(),'thấp nhất, cao nhất các quý')
ghi('p18_ti_le_tang_gia_2026q3',ti.iloc[-1],'%','quý III/2026','2026Q3',1)
for q in('2022Q3','2024Q3','2026Q1'):
    p=pd.Period(q,'Q'); ghi('p18_luong_'+q.lower(),cp[p]-(cp[p-1]+cp[p+1])/2,'điểm','số dư chi phí quý có lương tối thiểu mới trừ bình quân hai quý kề',q,1)
for y in(2022,2024): # tháng 7 có lương mới so các tháng 7 khác, ăn ngoài
    J=M.an_ngoai[(M.index.month.isin([7,8]))]; s=J.groupby(J.index.year).sum(min_count=2); s=s[s.index>=2016]; ghi(f'p18_anngoai_t7_{y}',s[y]-s.drop([2022,2024]).median(),'điểm %',f'ăn uống ngoài tháng 7-8/{y} trừ trung vị các năm không đổi lương giữa năm từ 2016',str(y),len(s))
exec(open(B/'tinh/cong.py').read()) if (B/'tinh/cong.py').exists() else None
exec(open(B/'tinh/sau_soat.py').read()) if (B/'tinh/sau_soat.py').exists() else None
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(),so=so),open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
