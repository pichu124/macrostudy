import csv, json, math, random
from datetime import date
from pathlib import Path
import numpy as np
B=Path(__file__).resolve().parent.parent; rng=np.random.default_rng(26)
S=json.load(open(B/'tinh/so.json')) if (B/'tinh/so.json').exists() else []
S=[x for x in S if not x['id'].startswith('26')]
def them(i,v,dv,cach,ky,n,kc=None,gc=None):
    x=dict(id=i,gia_tri=round(float(v),3),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=dict(thap=None if kc is None else round(float(kc[0]),3),cao=None if kc is None else round(float(kc[1]),3),kieu='không tính' if kc is None else kc[2]),dung_ket_noi=False)
    if gc:x['ghi_chu']=gc
    S.append(x); print(i,x['gia_tri'],dv,kc and [round(float(k),3) for k in kc[:2]],n)
R=list(csv.DictReader(open(B/'du-lieu/lien-ngan-hang.csv')))
f=lambda r,k: float(r[k]) if r[k] else None
d=lambda r: date.fromisoformat(r['ngay'])
# 26A
for k,t in (('qua_dem','qua đêm'),('thang3','3 tháng')):
    v=[(f(r,k),r['ngay']) for r in R if r['ngay'][:4]=='2026' and f(r,k) is not None]
    a,b=min(v),max(v)
    them(f'26A_{k}_thap',a[0],'%/năm',f'Thấp nhất trong các số đã ghi năm 2026, lãi {t}, ngày {a[1]}','2026',len(v)); them(f'26A_{k}_cao',b[0],'%/năm',f'Cao nhất, ngày {b[1]}','2026',len(v))
v=[(f(r,'qua_dem'),f(r,'thang3')) for r in R if r['ngay'][:4]=='2026' and f(r,'thang3') is not None]; v=np.array(v)
them('26A_ty_so_do_lech',v[:,0].std(ddof=1)/v[:,1].std(ddof=1),'lần','Độ lệch chuẩn lãi qua đêm chia độ lệch chuẩn lãi 3 tháng, cùng các ngày','2026',len(v))
# 26B
def cap(k,loc=lambda r:True,ngay=45):
    P=[r for r in R if f(r,k) is not None and loc(r)]
    return np.array([(f(b,'qua_dem')-f(a,'qua_dem'),f(b,k)-f(a,k)) for a,b in zip(P,P[1:]) if (d(b)-d(a)).days<=ngay])
def doc(X): x,y=X[:,0]-X[:,0].mean(),X[:,1]-X[:,1].mean(); return (x*y).sum()/(x*x).sum()
def bs(X,fn=doc,n=5000):
    o=[]
    for _ in range(n):
        Z=X[rng.integers(0,len(X),len(X))]
        if Z[:,0].std()>0:o.append(fn(Z))
    return (*np.nanpercentile(o,[2.5,97.5]),'lấy mẫu lại theo cặp, 95%')
C={'3thang_chinh':('thang3',lambda r:True),'1thang':('thang1',lambda r:True),'6thang':('thang6',lambda r:True),'1tuan':('tuan1',lambda r:True),'3thang_bo_3-2-2026':('thang3',lambda r:r['ngay']!='2026-02-03'),'3thang_truoc_7-2025':('thang3',lambda r:r['ngay']<'2025-07'),'3thang_tu_7-2025':('thang3',lambda r:r['ngay']>='2025-07')}
for n,(k,l) in C.items():
    X=cap(k,l); them('26B_doc_'+n,doc(X),'điểm % mỗi 1 điểm % lãi qua đêm',f'Độ dốc đổi lãi {k} theo đổi lãi qua đêm, cặp cách ≤45 ngày','2022–2026',len(X),bs(X),'Cặp số do báo chọn viết, lệch về lúc lãi nhảy')
X=cap('thang3'); Z=X[(X[:,0]!=0)&(X[:,1]!=0)]; them('26B_cung_chieu_3thang',100*np.mean(np.sign(Z[:,0])==np.sign(Z[:,1])),'% số cặp','Đổi cùng chiều qua đêm và 3 tháng','2022–2026',len(Z))
# 26C
E=list(csv.DictReader(open(B/'du-lieu/dot-bom-hut.csv')))
def wil(k,n,z=1.96):
    p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return c-h,c+h,'Wilson 95%'
dung=[(e['viec']=='bom')==(e['chieu_lai_qua_dem']=='giam') for e in E]
them('26C_so_dot',len(E),'đợt','Đợt có bài báo ghi cả bơm/hút và chiều lãi qua đêm','10/2022–12/2026',len(E))
them('26C_dung_chieu',sum(dung),'đợt','Bơm mà lãi giảm, hoặc hút mà lãi tăng','10/2022–12/2026',len(E))
w=wil(sum(dung),len(E)); them('26C_ty_le_dung',100*sum(dung)/len(E),'%','Tỷ lệ đợt đúng chiều','10/2022–12/2026',len(E),(w[0]*100,w[1]*100,w[2]))
bm=[x for x,e in zip(dung,E) if e['viec']=='bom']; w=wil(sum(bm),len(bm)); them('26C_bom_giam',100*sum(bm)/len(bm),'%','Chỉ tính đợt bơm: phần trăm đợt lãi giảm',f'{sum(bm)}/{len(bm)} đợt',len(bm),(w[0]*100,w[1]*100,w[2]))
d1=[x for x,e in zip(dung,E) if e['danh_sach']=='dau']; w=wil(sum(d1),len(d1)); them('26C_danh_sach_dau',100*sum(d1)/len(d1),'%','Chỉ 13 đợt chọn lúc đầu, bị sót 16 đợt','10/2022–12/2026',len(d1),(w[0]*100,w[1]*100,w[2]))
# 26D
T={r['ky']:r for r in csv.DictReader(open(B/'du-lieu/ty-gia-thang.csv'))}; ky=sorted(T)
def lui(m,k): i=ky.index(m)-k; return ky[i]
TB={}
for r in R: TB.setdefault(r['ngay'][:7],[]).append(f(r,'qua_dem'))
from statistics import mean
def hang(a):
    a=np.asarray(a,float); o=a.argsort(kind='stable'); q=np.empty(len(a)); q[o]=np.arange(len(a))
    for u in np.unique(a): q[a==u]=q[a==u].mean()
    return q
sp=lambda X: np.corrcoef(hang(X[:,0]),hang(X[:,1]))[0,1]
for c,k in (('vnd',3),('vnd',1),('vnd',12),('thb',3)):
    X=np.array([(100*(float(T[m][c])/float(T[lui(m,k)][c])-1),mean(v)) for m,v in TB.items() if m in T and T[m][c] and T[lui(m,k)][c]])
    them(f'26D_{c}_{k}thang',sp(X),'tương quan hạng (−1 tới 1)',f'Mức USD tăng so {c.upper()} trong {k} tháng và lãi qua đêm bình quân các số trong tháng','2022–2026',len(X),bs(X,sp), 'Phép thử giả' if c=='thb' else None)
# phép thử giả: đổi qua đêm của cặp này và cặp trước
P=[r for r in R]; dl=[(f(b,'qua_dem')-f(a,'qua_dem'),(d(b)-d(a)).days,i) for i,(a,b) in enumerate(zip(P,P[1:]))]
X=np.array([(a[0],b[0]) for a,b in zip(dl,dl[1:]) if a[1]<=45 and b[1]<=45]); them('26P_cap_truoc',doc(X),'độ dốc','Đổi lãi qua đêm của cặp này theo cặp ngay trước, phải bằng 0 nếu lãi đi ngẫu nhiên','2022–2026',len(X),bs(X),'Phép thử giả')
# 26E
G={}
for r in csv.DictReader(open(B/'../laisuat/du-lieu/ifs-thang.csv')):
    if r['chuoi']=='gui': G[r['thang']]=float(r['gia_tri'])
import shutil
with open(B/'du-lieu/lai-gui-ifs.csv','w') as g:
    g.write('thang,lai_gui,nguon,dia_chi\n'); [g.write(f"{m},{x},IMF IFS qua DBnomics,https://db.nomics.world/IMF/IFS/M.VN.FIDR_PA\n") for m,x in sorted(G.items()) if m>='2021']
for m in ('2022-09','2022-10','2022-12','2023-02','2023-09','2023-12'):
    if m in G: them('26E_gui_'+m,G[m],'%/năm','Lãi gửi IMF/IFS',m,1)
print({m:round(mean(v),2) for m,v in TB.items()}); print({m:x for m,x in G.items() if m>='2022-08'})
def o(ngay,k): return [f(r,k) for r in R if r['ngay']==ngay][0]
for k,t in (('qua_dem','qua đêm'),('thang3','3 tháng')):
    them(f'26E_doi_{k}',mean([o('2026-09-11',k),o('2026-09-23',k)])-o('2025-03-07',k),'điểm %',f'Bình quân 11 và 23/9/2026 trừ 7/3/2025, lãi {t}','3/2025–9/2026',3)
them('26E_doi_gui',(6.6+8.1)/2-(4.5+5.5)/2,'điểm %','Giữa khoảng lãi gửi 6–12 tháng bình quân: 9/2026 trừ 5/2025','5/2025–9/2026',2)
r=R[-1]; them('26E_chenh_nay',f(r,'thang3')-f(r,'qua_dem'),'điểm %','Lãi 3 tháng trừ qua đêm','23/12/2026',1)
r=[x for x in R if x['ngay']=='2026-02-03'][0]; them('26E_chenh_3-2',f(r,'thang3')-f(r,'qua_dem'),'điểm %','Lãi 3 tháng trừ qua đêm','3/2/2026',1)
json.dump(S,open(B/'tinh/so.json','w'),ensure_ascii=False,indent=1)
