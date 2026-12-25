"""Tính lại mọi số của thẻ 22, 23 từ du-lieu/*.csv, ghi ket-qua.json"""
import json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
G=Path(__file__).resolve().parents[1]
d=pd.read_csv(G/'du-lieu/my.csv'); d['m']=d.chuoi.str.split('/').str[-1]
def s(m):
    x=d[d.m==m]; k=x.ky.astype(str)
    if 'Q' in k.iloc[0]: ix=pd.PeriodIndex(k.str.replace('-',''),freq='Q')
    elif len(k.iloc[0])==4: ix=pd.PeriodIndex(k,freq='Y')
    elif m.startswith('FL'): ix=pd.PeriodIndex(pd.to_datetime(k),freq='Q')
    else: ix=pd.PeriodIndex(k.str[:7],freq='M')
    return pd.Series(x.gia_tri.astype(float).values,index=ix).sort_index()
qm=lambda x:x.groupby(x.index.asfreq('Q')).mean()[x.groupby(x.index.asfreq('Q')).size()==3]
dl=lambda x,k=1:100*np.log(x).diff(k)
R=[]
def ghi(i,v,dv,cach,ky,n=1,lo=None,hi=None,kieu='không tính',note=None):
    r=dict(id=i,gia_tri=round(float(v),4),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=dict(thap=None if lo is None else round(float(lo),4),cao=None if hi is None else round(float(hi),4),kieu=kieu),dung_ket_noi=False)
    if note: r['ghi_chu']=note
    R.append(r); print(i,r['gia_tri'],r['khong_chac']['thap'],r['khong_chac']['cao'],n)
def nw(y,X,cot,L=4):
    z=pd.concat([y.rename('y'),X],axis=1).dropna(); Y=z.y.values; A=np.column_stack([np.ones(len(z)),z.drop(columns='y').values]); c=list(z.columns[1:])
    I=np.linalg.inv(A.T@A); b=I@A.T@Y; u=(Y-A@b)[:,None]*A; S=u.T@u
    for l in range(1,L+1): g=u[l:].T@u[:-l]; S+=(1-l/(L+1))*(g+g.T)
    V=I@S@I*len(z)/(len(z)-A.shape[1]); w=np.array([0]+[1.0 if k in cot else 0 for k in c]); e=w@b; se=np.sqrt(w@V@w); return e,e-1.96*se,e+1.96*se,len(z)
lag=lambda x,ks,p:pd.DataFrame({f'{p}{k}':x.shift(k) for k in ks})
def cat(x,a,b,bo=None):
    x=x.copy(); q=x.index; m=(q<pd.Period(a,'Q'))|(q>pd.Period(b,'Q'))
    if bo: m|=(q>=pd.Period(bo[0],'Q'))&(q<=pd.Period(bo[1],'Q'))
    x[m]=np.nan; return x
COV=('2020Q1','2021Q4'); C95='95%'
# ---------- Thẻ 22
C={k:s(v) for k,v in dict(chung='DPCERA-Q',hang='DGDSRA-Q',dich_vu='DSERRA-Q',noi_that='DFDHRA-Q',quan_ao='DCLORA-Q',giai_tri='DREQRA-Q',xe='DMOTRA-Q',y_te='DHLCRA-Q',thuc_pham='DFXARA-Q',ben_khac='DODGRA-Q').items()}
Y=qm(s('W875RX-M')); y=dl(Y); dv='% tiêu dùng thật / +1% thu nhập thật trừ trợ cấp, cộng một năm'
def A(i,c,a,b,bo=None,ks=(0,1,2,3),note=None):
    X=lag(y,ks,'y'); e=nw(cat(dl(c),a,b,bo),X,list(X.columns)); ghi(i,e[0],dv,'hồi quy theo quý, Newey-West',f'{a}..{b}'+(' bỏ 2020-2021' if bo else ''),e[3],e[1],e[2],C95,note)
A('A1_chinh',C['chung'],'1985Q1','2019Q4'); A('A2_tu_2010',C['chung'],'2010Q1','2026Q3',COV); A('A3_chi_quy_truoc',C['chung'],'1985Q1','2019Q4',ks=(1,2,3,4))
X=lag(dl(Y,4),(0,),'y'); e=nw(cat(dl(C['chung'],4),'1985Q1','2019Q4'),X,['y0']); ghi('A4_so_cung_ky',e[0],dv,'đổi so cùng quý năm trước','1985Q1..2019Q4',e[3],e[1],e[2],C95)
for k in ('hang','dich_vu','noi_that','quan_ao','xe','y_te','thuc_pham'): A('A1_'+k,C[k],'1985Q1','2019Q4',note='phép thử phải ra gần 0' if k=='y_te' else None)
P=lambda m:s(m+'-M'); T1,T2=pd.Period('2023-01','M'),pd.Period('2025-01','M'); Tc=pd.Period('2026-10','M')
nhap=dict(DFDHR='nội thất',DREQR='giải trí',DCLOR='quần áo',DODGR='bền khác'); it=dict(DFSAR='ăn uống',DRCAR='dv giải trí',DOTSR='dv khác',DHLCR='y tế',DHSGR='nhà ở',DIFSR='tài chính')
toc=lambda x,a,b:1200*np.log(x[b]/x[a])/((b-a).n)
def did(ten,a,b,c,kieu):
    f=lambda m:(toc(P(m+('G' if kieu=='gia' else 'X')),b,c)-toc(P(m+('G' if kieu=='gia' else 'X')),a,b)); u=[f(m) for m in nhap]; v=[f(m) for m in it]
    se=np.sqrt(np.var(u,ddof=1)/4+np.var(v,ddof=1)/6); e=np.mean(u)-np.mean(v)
    ghi(ten,e,'điểm % mỗi năm, nhóm nhập nhiều trừ nhóm ít nhập','hiệu của hiệu, 4 nhóm so 6 nhóm',f'{b}..{c} so {a}..{b}',10,e-2.31*se,e+2.31*se,'95%, t 8 bậc, chỉ 10 nhóm')
for k in ('gia','luong'):
    did('B1_'+k,T1,T2,Tc,k); did('B1_gia_lap_2017_'+k,pd.Period('2015-01','M'),pd.Period('2017-01','M'),pd.Period('2018-01','M'),k)
g=lambda x,a,b:100*(x[b]/x[a]-1)
for m,t in {**nhap,'DMOTR':'xe','DGDSR':'hàng','DSERR':'dịch vụ'}.items():
    ghi(f'B2_gia_{m}',g(P(m+'G'),T2,Tc),'%','giá, so thẳng: '+t,'2025-01..2026-10'); ghi(f'B2_luong_{m}',g(P(m+'X'),T2,Tc),'%','lượng, so thẳng: '+t,'2025-01..2026-10')
    ghi(f'B2_gia_truoc_{m}',g(P(m+'G'),T1,T2),'%','giá, so thẳng: '+t,'2023-01..2025-01')
q=lambda t:pd.Period(t,'Q')
for k,c in C.items():
    ghi(f'D_2008_{k}',g(c,q('2007Q4'),q('2009Q2')),'%','lượng, so thẳng','2007Q4..2009Q2'); ghi(f'D_2022_{k}',g(c,q('2021Q4'),q('2023Q4')),'%','lượng, so thẳng','2021Q4..2023Q4')
    ghi(f'H_yoy_{k}',g(c,q('2025Q3'),q('2026Q3')),'%','lượng, so cùng quý năm trước','2026Q3')
M=lambda t:pd.Period(t,'M')
for i,m,t in (('H_tieu_dung_10','DPCERX-M','tiêu dùng thật'),('H_hang_10','DGDSRX-M','hàng hóa thật'),('H_dich_vu_10','DSERRX-M','dịch vụ thật'),('H_noi_that_10','DFDHRX-M','nội thất'),('H_quan_ao_10','DCLORX-M','quần áo giày dép'),('H_thu_nhap_10','A067RX-M','thu nhập khả dụng thật'),('H_thu_nhap_tru_tro_cap_10','W875RX-M','thu nhập thật trừ trợ cấp'),('H_giai_tri_10','DREQRX-M','đồ giải trí')):
    x=s(m); ghi(i,g(x,M('2025-10'),M('2026-10')),'%',t+', so cùng tháng năm trước','2026-10'); ghi(i.replace('_10','_3t'),100*(x['2026-08':'2026-10'].mean()/x['2025-08':'2025-10'].mean()-1),'%',t+', ba tháng 8-10 so cùng kỳ','2026-08..2026-10')
x=s('A072RC-M'); ghi('H_tiet_kiem',x['2026-10'],'% thu nhập khả dụng','tỷ lệ tiết kiệm','2026-10'); ghi('H_tiet_kiem_2015_2019',x['2015-01':'2019-12'].mean(),'% thu nhập khả dụng','bình quân','2015..2019',60); ghi('H_tiet_kiem_2025_10',x['2025-10'],'% thu nhập khả dụng','tỷ lệ tiết kiệm','2025-10')
v=pd.read_csv(G/'du-lieu/vn_xuat_khau.csv'); v['ky']=pd.PeriodIndex(v.nam.astype(str)+'-'+v.thang.astype(str).str.zfill(2),freq='M')
def vn(mh,nuoc): 
    z=v[(v.mat_hang==mh)&(v.nuoc==nuoc)].groupby('ky').nghin_usd.sum().asfreq('M') if False else v[(v.mat_hang==mh)&(v.nuoc==nuoc)].groupby('ky').nghin_usd.sum()
    z=z.groupby(z.index.asfreq('Q')).agg(['sum','size']); z=z[z['size']==3]['sum']; return z
yoy=lambda x:pd.Series({p:100*np.log(x[p]/x[p-4]) for p in x.index if p-4 in x.index})
def E(i,a,b,ky='2021Q1..2026Q3'):
    z=pd.concat([a,b],axis=1).dropna(); z=z[z.index>=q('2021Q1')]; r=z.corr().iloc[0,1]; n=len(z); f=np.arctanh(r); h=1.96/np.sqrt(n/3-3) if n/3>3.5 else 9
    ghi(i,r,'hệ số tương quan','đổi so cùng quý năm trước; sai số tính như chỉ có n/3 quan sát độc lập',ky,n,np.tanh(f-h),np.tanh(f+h),'95% xấp xỉ')
W={k:vn(m,'Mỹ') for k,m in dict(go='Gỗ và sản phẩm gỗ',giay='Giầy dép các loại',may='Hàng dệt may').items()}; J={k:vn(m,'Nhật Bản') for k,m in dict(go='Gỗ và sản phẩm gỗ',giay='Giầy dép các loại',may='Hàng dệt may').items()}
for k,c in dict(go='noi_that',giay='quan_ao',may='quan_ao').items(): E(f'E_{k}_my',yoy(W[k]),yoy(C[c])); E(f'E_{k}_nhat',yoy(J[k]),yoy(C[c]))
for k,m in dict(go='Gỗ và sản phẩm gỗ',giay='Giầy dép các loại',may='Hàng dệt may').items():
    z=v[(v.mat_hang==m)&(v.nuoc=='Mỹ')].groupby(['nam','thang']).nghin_usd.sum()
    f=lambda n,a,b:z[n].loc[a:b].sum(); ghi(f'V_{k}_9t_2026',f(2026,1,9)/1e6,'tỷ USD','cộng 9 tháng sang Mỹ','2026-01..2026-09',9); ghi(f'V_{k}_9t_tang',100*(f(2026,1,9)/f(2025,1,9)-1),'%','9 tháng 2026 so cùng kỳ, sang Mỹ','2026-01..2026-09',9); ghi(f'V_{k}_q3_tang',100*(f(2026,7,9)/f(2025,7,9)-1),'%','quý 3/2026 so cùng kỳ, sang Mỹ','2026Q3',3); ghi(f'V_{k}_2023',100*(f(2023,1,12)/f(2022,1,12)-1),'%','cả năm 2023 so 2022, sang Mỹ','2023',12)
# ---------- Thẻ 23
H=dl(s('B944RA-Q')); tb=qm(s('RIFLGFCY10_N.M')); dr=tb.diff(); mg=qm(s('RMMPCCFC_N.M')); c1=dl(C['chung']); dvn='% lượng xây nhà riêng lẻ / +1 điểm lãi, cộng tám quý'
def N(i,yv,r,a,b,bo=None,ctrl=True,ks=range(1,9),don=dvn,note=None):
    X=lag(r,ks,'r'); cot=list(X.columns)
    if ctrl: X=pd.concat([X,lag(c1,(1,2,3,4),'c')],axis=1)
    e=nw(cat(yv,a,b,bo),X,cot,L=4); ghi(i,e[0],don,'hồi quy theo quý, Newey-West',f'{a}..{b}'+(f' bỏ {bo[0]}..{bo[1]}' if bo else ''),e[3],e[1],e[2],C95,note)
N('N1_chinh',H,dr,'1985Q1','2019Q4'); N('N2_lai_vay_30_nam',H,mg.diff(),'1985Q1','2016Q3'); N('N3_toi_2026',H,dr,'1985Q1','2026Q3',COV); N('N4_khong_tieu_dung',H,dr,'1985Q1','2019Q4',ctrl=False); N('N5_bo_2006_2010',H,dr,'1985Q1','2019Q4',('2006Q1','2010Q4'))
N('N6_thu_y_te',dl(C['y_te']),dr,'1985Q1','2019Q4',don='% chi y tế thật / +1 điểm lãi, cộng tám quý',note='phép thử phải ra gần 0'); N('N7_thu_lai_quy_sau',H,dr,'1985Q1','2019Q4',ks=(-1,-2,-3,-4),don='% xây nhà / +1 điểm lãi của bốn quý SAU',note='phép thử phải ra gần 0')
N('N8_chung_cu',dl(s('B292RA-Q')),dr,'1985Q1','2019Q4',don='% lượng xây chung cư / +1 điểm lãi, cộng tám quý'); N('N9_toan_bo_nha_o',dl(s('A011RA-Q')),dr,'1985Q1','2019Q4',don='% đầu tư nhà ở / +1 điểm lãi, cộng tám quý')
h=s('B944RA-Q')
for t,a,b in (('1994','1993Q4','1994Q4'),('1999','1998Q4','2000Q1'),('2013','2013Q1','2013Q4'),('2018','2017Q3','2018Q4'),('2022','2021Q4','2022Q4'),('2023','2022Q4','2023Q4')):
    ghi(f'P_{t}_lai',tb[q(b)]-tb[q(a)],'điểm','lợi suất 10 năm, bình quân quý',f'{a}..{b}'); ghi(f'P_{t}_xay',g(h,q(a),q(b)+4),'%','xây nhà riêng lẻ tới bốn quý sau',f'{a}..{q(b)+4}')
ghi('P_2026_lai',s('RIFLGFCY10_N.M')['2026-11']-s('RIFLGFCY10_N.M')['2025-11'],'điểm','lợi suất 10 năm, tháng 11 so cùng tháng','2025-11..2026-11'); ghi('H_10_nam',s('RIFLGFCY10_N.M')['2026-11'],'%','lợi suất trái phiếu Mỹ 10 năm, bình quân tháng','2026-11')
ghi('H_xay_rieng_le_yoy',g(h,q('2025Q3'),q('2026Q3')),'%','xây nhà riêng lẻ thật, so cùng quý','2026Q3'); ghi('H_xay_rieng_le_tu_dinh',g(h,h['2021Q1':'2022Q4'].idxmax(),q('2026Q3')),'%','xây nhà riêng lẻ thật so với quý cao nhất 2021-2022',f"{h['2021Q1':'2022Q4'].idxmax()}..2026Q3"); a=s('A011RA-Q'); ghi('H_dau_tu_nha_yoy',g(a,q('2025Q3'),q('2026Q3')),'%','đầu tư nhà ở thật, so cùng quý','2026Q3'); a=s('B292RA-Q'); ghi('H_chung_cu_yoy',g(a,q('2025Q3'),q('2026Q3')),'%','xây chung cư thật, so cùng quý','2026Q3')
no=s('FL153165105.Q'); lai=s('W498RC-A'); b=no.groupby(no.index.year).mean()
for n in (2007,2012,2019,2021,2022,2023,2024,2025): ghi(f'K_lai_dang_tra_{n}',100*lai[str(n)]/b[n],'%','tiền lãi cả năm / dư nợ bình quân',str(n))
z=(mg-tb)['1985Q1':'2016Q3']; ghi('K_chenh_30_nam_10_nam',z.mean(),'điểm','lãi vay 30 năm trừ lợi suất 10 năm','1985Q1..2016Q3',len(z))
E('F_go_my_xay_nha',yoy(W['go']),yoy(h)); E('F_go_nhat_xay_nha',yoy(J['go']),yoy(h)); E('F_noi_that_xay_nha',yoy(C['noi_that']),yoy(h))
z=pd.concat([yoy(C['noi_that']),yoy(h)],axis=1).dropna()['1985Q1':'2019Q4']; ghi('F_noi_that_xay_nha_1985_2019',z.corr().iloc[0,1],'hệ số tương quan','đổi so cùng quý năm trước','1985Q1..2019Q4',len(z))
# ---------- số chép từ nghiên cứu (không phải tự tính)
if (G/'tinh/them.py').exists(): exec((G/'tinh/them.py').read_text())
if (G/'tinh/sau_soat.py').exists(): exec((G/'tinh/sau_soat.py').read_text())
json.dump(dict(phuong_phap_sha256=hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),so=R),open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
