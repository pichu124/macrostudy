"""Mọi phép ước lượng của thẻ 38, 39 -> tinh/ket-qua.json. Chạy: python3 tinh/d_tinh.py"""
import json,hashlib,itertools
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
B=Path(__file__).resolve().parent.parent; D=B/'du-lieu'
KQ=[]
def g(id,v,dv,cach,ky,n=None,kc=None,ghi=None):
    d=dict(id=id,gia_tri=round(float(v),4),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=dict(thap=round(float(kc[0]),4),cao=round(float(kc[1]),4),kieu=kc[2]) if kc else None,dung_ket_noi=False)
    if ghi: d['ghi_chu']=ghi
    KQ.append(d); print(id,d['gia_tri'],kc and [round(x,2) for x in kc[:2]],n)
pc=lambda x:100*(np.exp(x)-1)
# ---- 38 A
N=pd.read_csv(D/'khach_nam.csv').pivot_table(index='nuoc',columns='nam',values='nghin_luot')
L=np.log(N)
W5=['British','French','German','Spanish','Italian']; C7=['Belgian','Dutch','Swiss','American','Canadian','Australian','New Zealander']; BA=['Danish','Norwegian','Swedish']
def did(x,t,c):
    d=x[t].mean()-x[c].mean(); al=list(t)+list(c)
    ps=np.array([x[list(s)].mean()-x[[k for k in al if k not in s]].mean() for s in itertools.combinations(al,len(t))])
    p=(np.abs(ps)>=abs(d)-1e-12).mean(); q=np.quantile(ps,[.05,.95])
    return d,(pc(d-q[1]),pc(d-q[0]),'khoảng 90% từ đổi nhãn nước'),p,len(al)
def G(id,x,t,c,ky,cach,ghi=''):
    d,k,p,n=did(x,t,c); g(id,pc(d),'%',cach,ky,n,k,f'{ghi} xác suất tình cờ {p:.2f}'.strip()); return d
c='tăng khách nhóm được miễn thị thực trừ nhóm chưa được miễn'
a=G('A_mien_2015',L[2016]-L[2014],W5,C7,'2014→2016',c)
G('A_gia_truoc',(L[2014]-L[2010])/2,W5,C7,'2010→2014, tính theo 2 năm','phép thử: trước khi có chính sách')
G('A_gia_bac_au',L[2016]-L[2014],BA,C7,'2014→2016','phép thử: Bắc Âu, đã miễn từ trước')
G('A_mien_2018',L[2018]-L[2014],W5,C7,'2014→2018',c)
eu=['Belgian','Dutch','Swiss']; G('A_mien_so_chau_au',L[2016]-L[2014],W5,eu,'2014→2016','so riêng với Bỉ, Hà Lan, Thụy Sĩ')
g('A_tang_nhom_mien',pc((L[2016]-L[2014])[W5].mean()),'%','tăng bình quân 5 nước được miễn','2014→2016',5)
g('A_tang_nhom_so',pc((L[2016]-L[2014])[C7].mean()),'%','tăng bình quân 7 nước chưa được miễn','2014→2016',7)
# ---- 38 B
M=pd.read_csv(D/'khach_thang.csv'); M['nuoc']=M.nuoc.replace({'Ô-xtrây-li-a':'Ôx-trây-li-a','Ấn độ':'Ấn Độ'})
M=M.pivot_table(index='ky',columns='nuoc',values='luot',aggfunc='first')
T=['Hà Lan','Bỉ','Thụy Sỹ','Ba Lan']; E=['Vương quốc Anh','Pháp','Đức','I-ta-li-a','Tây Ban Nha','Thụy Điển','Đan Mạch','Na Uy']; X=['Hoa Kỳ','Ca-na-đa','Ôx-trây-li-a','Niu-di-lân']
def ky(a,b): return [str(p) for p in pd.period_range(a,b,freq='M')]
def tang(a,b,lui=12):
    k=ky(a,b); k0=[str(pd.Period(x)-lui) for x in k]
    return np.log(M.loc[k].sum()/M.loc[k0].sum())
s1=tang('2025-09','2026-08'); s1b=tang('2025-10','2026-08'); s0=tang('2024-10','2025-08')
c='tăng khách nhóm mới được miễn trừ nhóm so sánh, 12 tháng sau 8/2025'
G('B_mien_2025',s1,T,E,'9/2025–8/2026 so cùng kỳ',c+' (so nước Tây, Bắc Âu đã miễn sẵn)')
G('B_mien_2025_so_xa',s1,T,X,'9/2025–8/2026 so cùng kỳ',c+' (so Mỹ, Canada, Úc, Niu Di-lân)')
G('B_gia_2024',s0,T,E,'10/2024–8/2025 so cùng kỳ','phép thử: ngày giả một năm trước',ghi='bắt đầu tháng 10 vì số Ba Lan có từ 10/2023;')
G('B_gia_2024_so_xa',s0,T,X,'10/2024–8/2025 so cùng kỳ','phép thử: ngày giả một năm trước')
G('B_tru_da_san_co',s1b-s0,T,E,'10–8, năm sau trừ năm trước','hiệu số sau khi trừ đà của năm trước')
G('B_ha_lan_bi',s1,['Hà Lan','Bỉ'],E,'9/2025–8/2026 so cùng kỳ','chỉ Hà Lan, Bỉ (chưa từng được miễn theo tour)')
for k,v in dict(ha_lan='Hà Lan',bi='Bỉ',thuy_si='Thụy Sỹ',ba_lan='Ba Lan').items(): g('B_'+k,pc(s1[v]),'%','tăng khách '+v,'9/2025–8/2026 so cùng kỳ')
g('B_nhom_da_mien',pc(s1[E].mean()),'%','tăng bình quân 8 nước đã miễn sẵn','9/2025–8/2026 so cùng kỳ',8)
g('B_nhom_chua_mien',pc(s1[X].mean()),'%','tăng bình quân Mỹ, Canada, Úc, Niu Di-lân','9/2025–8/2026 so cùng kỳ',4)
# ---- 38 C
import re
exec(re.search(r"MA=dict\(.*?\nMA\['New Zealander'\]='NZL'",(B/'tinh/c_gom.py').read_text(),re.S)[0])
W=pd.read_csv(D/'wb.csv'); w={k:x.pivot_table(index='nuoc',columns='nam',values='gia_tri') for k,x in W.groupby('chi_so')}
fx=w['fx']; cp=w['cpi']; rer=np.log(fx.loc['VNM']/fx*cp/cp.loc['VNM'])
R=[]
for n,m in MA.items():
    for y in range(2015,2026):
        if n in L.index and m in w['gdp'].index:
            v=lambda f:f if np.isfinite(f) else np.nan
            try: R.append(dict(nuoc=n,nam=y,k=100*(L.loc[n].get(y,np.nan)-L.loc[n].get(y-1,np.nan)),gdp=w['gdp'].loc[m].get(y,np.nan),gdp1=w['gdp'].loc[m].get(y+1,np.nan),tg=100*(rer.loc[m].get(y,np.nan)-rer.loc[m].get(y-1,np.nan)),tg1=100*(rer.loc[m].get(y+1,np.nan)-rer.loc[m].get(y,np.nan))))
            except KeyError: pass
P=pd.DataFrame(R); P.to_csv(D/'bang_nuoc_nam.csv',index=False)
def hq(d,xs):
    d=d.dropna(subset=['k']+xs); Z=pd.concat([d[xs],pd.get_dummies(d.nam,dtype=float)],axis=1)
    m=sm.OLS(d.k,Z).fit(cov_type='cluster',cov_kwds=dict(groups=pd.factorize(d.nuoc)[0])); return m,len(d)
def GC(id,d,xs,x,ky,cach):
    m,n=hq(d,xs); ci=m.conf_int(.1).loc[x]; g(id,m.params[x],'% khách cho mỗi 1%',cach,ky,n,(ci[0],ci[1],'khoảng 90%, gom theo nước'))
tr=P[P.nam.between(2015,2019)]; sau=P[P.nam.between(2024,2025)]; b3=tr[~tr.nuoc.isin(['Chinese','Korean','Russian'])]
for nm,d,k in (('',tr,'2015–2019'),('_bo3',b3,'2015–2019, bỏ Trung Quốc, Hàn, Nga'),('_sau_dich',sau,'2024–2025')):
    GC('C_gdp'+nm,d,['gdp','tg'],'gdp',k,'tăng khách theo tăng GDP nước gửi, cùng năm'); GC('C_ty_gia'+nm,d,['gdp','tg'],'tg',k,'tăng khách theo đồng tiền nước gửi mạnh lên so với VND (đã trừ giá cả)')
GC('C_gia_gdp_nam_sau',tr,['gdp','tg','gdp1','tg1'],'gdp1','2015–2019','phép thử: GDP năm sau'); GC('C_gia_ty_gia_nam_sau',tr,['gdp','tg','gdp1','tg1'],'tg1','2015–2019','phép thử: tỷ giá năm sau')
d=tr.copy(); 
for c0 in ('k','gdp','tg'): d[c0]=d[c0]-d.groupby('nuoc')[c0].transform('mean')
GC('C_gdp_trong_nuoc',d,['gdp','tg'],'gdp','2015–2019','chỉ nhìn thay đổi trong từng nước'); GC('C_ty_gia_trong_nuoc',d,['gdp','tg'],'tg','2015–2019','chỉ nhìn thay đổi trong từng nước')
# ---- 38 D
CH={'Bỉ':1752.9,'Cam-pu-chia':472.9,'Ca-na-đa':1325.5,'CHND Trung Hoa':861.1,'Đài Loan':757.6,'Đan Mạch':1574.1,'Đức':1184.6,'Hà Lan':1162.7,'Hàn Quốc':937.5,'Hoa Kỳ':1426.0,'In-đô-nê-xi-a':576.0,'I-ta-li-a':1171.5,'Lào':524.5,'Liên bang Nga':979.7,'Ma-lai-xi-a':794.8,'Na Uy':1787.3,'Nhật Bản':1490.9,'Niu-di-lân':1236.5,'Ôx-trây-li-a':1202.7,'Pháp':1299.8,'Phi-li-pin':2181.2,'Tây Ban Nha':1217.9,'Thái Lan':608.8,'Thụy Điển':864.9,'Thụy Sỹ':1655.6,'Vương quốc Anh':1483.1,'Xin-ga-po':908.1}
pd.Series(CH,name='usd_moi_luot_2024').rename_axis('nuoc').to_csv(D/'chi_tieu_2024.csv')
S=lambda y:M.loc[ky(f'{y}-01',f'{y}-11'),list(CH)].sum()
a5,a6=S(2025),S(2026); ch=pd.Series(CH)
g('D_luot',100*(a6.sum()/a5.sum()-1),'%','tăng lượt khách của 27 nước có số chi tiêu','11 tháng 2026 so cùng kỳ',27)
g('D_tien_co_cau',100*((a6*ch).sum()/(a5*ch).sum()-1),'%','tăng tiền nếu mỗi nước giữ mức chi năm 2024','11 tháng 2026 so cùng kỳ',27)
xp=ch.drop('Phi-li-pin').index; g('D_tien_bo_phi',100*((a6*ch)[xp].sum()/(a5*ch)[xp].sum()-1),'%','như trên, bỏ Philippines (mức chi 2024 khác thường)','11 tháng 2026 so cùng kỳ',26)
tt=M['TỔNG SỐ']; k6,k5=ky('2026-01','2026-11'),ky('2025-01','2025-11')
g('D_tong_11t',tt[k6].sum()/1e6,'triệu lượt','tổng khách 11 tháng (tháng 11 là ước tính)','1–11/2026'); g('D_tong_tang',100*(tt[k6].sum()/tt[k5].sum()-1),'%','tổng khách so cùng kỳ','1–11/2026')
ng=M['Liên bang Nga']; g('D_nga_phan_tang',100*(ng[k6].sum()-ng[k5].sum())/(tt[k6].sum()-tt[k5].sum()),'%','phần của Nga trong số khách tăng thêm','1–11/2026')
hq0=M['Hàn Quốc']; g('D_han',100*(hq0[k6].sum()/hq0[k5].sum()-1),'%','khách Hàn Quốc so cùng kỳ','1–11/2026'); g('D_nga',ng[k6].sum()/ng[k5].sum(),'lần','khách Nga so cùng kỳ','1–11/2026')
g('D_can_thang_12',25-tt[k6].sum()/1e6,'triệu lượt','số khách tháng 12 cần có để đạt 25 triệu','12/2026'); g('D_thang_12_2025',tt['2025-12']/1e6,'triệu lượt','khách tháng 12/2025','12/2025')
g('D_thang_11',100*(tt['2026-11']/tt['2025-11']-1),'%','khách tháng 11 so cùng kỳ','11/2026')
for y in range(3,0,-1): pass
for i,m in enumerate(('2026-08','2026-09','2026-10')): g('D_tang_'+m.replace('-','_'),100*(tt[m]/tt[m.replace('2026','2025')]-1),'%','khách so cùng kỳ',m)
# ---- 39 E
V=pd.read_csv(D/'vn_xuat_khau_hang_nuoc.csv'); V['ky']=V.nam.astype(str)+'-'+V.thang.astype(int).astype(str).str.zfill(2)
V=V[V.mat_hang.isin(['Hàng dệt may','Giầy dép các loại'])].pivot_table(index='ky',columns=['mat_hang','nuoc'],values='nghin_usd',aggfunc='sum')
Q=V.copy(); Q.index=pd.PeriodIndex(Q.index,freq='M').asfreq('Q'); q=Q.groupby(level=0).agg(lambda x:x.sum() if len(x)==3 else np.nan)
SM=pd.read_csv(D/'suc_mua.csv').pivot_table(index='ky',columns='chuoi',values='gia_tri'); SM.index=pd.PeriodIndex(SM.index,freq='M').asfreq('Q'); sq=SM.groupby(level=0).agg(lambda x:x.mean() if x.notna().sum()==3 else np.nan)
al=pd.period_range('2018Q1','2026Q4',freq='Q'); q=q.reindex(al); sq=sq.reindex(al)
yy=lambda s:100*(np.log(s)-np.log(s.shift(4)))
MH={'may':['Hàng dệt may'],'giay':['Giầy dép các loại'],'ca_hai':['Hàng dệt may','Giầy dép các loại']}
def xk(h,ns): return yy(sum(q[(m,n)] for m in MH[h] for n in ns))
def GE(id,y,x,cach,tu='2021Q1',tre=0):
    z=pd.concat([y,x.shift(tre)],axis=1).loc[tu:].dropna(); z.columns=['y','x']
    m=sm.OLS(z.y,sm.add_constant(z.x)).fit(cov_type='HAC',cov_kwds=dict(maxlags=4)); ci=m.conf_int(.1).loc['x']
    g(id,m.params['x'],'% hàng xuất cho mỗi 1%',cach,f'{z.index[0]}–{z.index[-1]}',len(z),(ci[0],ci[1],'khoảng 90%, Newey–West 4 quý'),f'R2 {m.rsquared:.2f}')
qa,yt=yy(sq.us_DCLORX),yy(sq.us_DHLCRX)
for h in MH: GE(f'E_my_{h}',xk(h,['Mỹ']),qa,f'xuất sang Mỹ ({h}) theo chi tiêu thật quần áo giày dép của người Mỹ')
GE('E_my_bo_2021',xk('ca_hai',['Mỹ']),qa,'như trên, bỏ năm 2021','2022Q1')
for t in (1,2): GE(f'E_my_tre{t}',xk('ca_hai',['Mỹ']),qa,f'sức mua đi trước {t} quý','2021Q1',t)
GE('E_gia_y_te',xk('ca_hai',['Mỹ']),yt,'phép thử: chi tiêu y tế Mỹ'); GE('E_gia_nam_sau',xk('ca_hai',['Mỹ']),qa,'phép thử: chi tiêu quần áo một năm sau',tre=-4)
GE('E_gia_nhat_han',xk('ca_hai',['Nhật Bản','Hàn Quốc']),qa,'phép thử: hàng sang Nhật, Hàn theo chi tiêu Mỹ'); GE('E_eu',xk('ca_hai',['EU']),yy(sq.eu_tong21),'xuất sang EU theo lượng bán lẻ EU'); GE('E_eu_bo_2021',xk('ca_hai',['EU']),yy(sq.eu_tong21),'xuất sang EU theo lượng bán lẻ EU, bỏ 2021','2022Q1')
nm=lambda y,h,n:q.loc[f'{y}Q1':f'{y}Q4',[(m,n) for m in MH[h]]].sum().sum()
for h in ('may','giay'): 
    for n,t in (('Mỹ','my'),('EU','eu')): g(f'E_{h}_{t}_2023',100*(nm(2023,h,n)/nm(2022,h,n)-1),'%',f'{h} sang {n}, cả năm','2023 so 2022')
S2=pd.read_csv(D/'suc_mua.csv').pivot_table(index='ky',columns='chuoi',values='gia_tri'); g('E_nguoi_my_2023',100*(S2.us_DCLORX.loc['2023-01':'2023-12'].mean()/S2.us_DCLORX.loc['2022-01':'2022-12'].mean()-1),'%','chi tiêu thật quần áo giày dép của người Mỹ','2023 so 2022')
g('E_nguoi_my_2026',100*(S2.us_DCLORX.loc['2026-08':'2026-10'].mean()/S2.us_DCLORX.loc['2025-08':'2025-10'].mean()-1),'%','chi tiêu thật quần áo giày dép của người Mỹ','8–10/2026 so cùng kỳ')
c9=lambda y,h,n:V.loc[f'{y}-01':f'{y}-09',[(m,n) for m in MH[h]]].sum().sum()
for h in ('may','giay'):
    for n,t in (('Mỹ','my'),('EU','eu')): g(f'E_{h}_{t}_9t26',100*(c9(2026,h,n)/c9(2025,h,n)-1),'%',f'{h} sang {n}','9 tháng 2026 so cùng kỳ')
# ---- 39 F
KH=['EU','Nhật Bản','Hàn Quốc','Ô-xtrây-li-a']
def dF(h,a,b,lui):
    k=ky(a,b); k0=[str(pd.Period(x)-lui) for x in k]; f=lambda ns:np.log(V.loc[k,[(m,n) for m in MH[h] for n in ns]].sum().sum()/V.loc[k0,[(m,n) for m in MH[h] for n in ns]].sum().sum())
    return f(['Mỹ'])-f(KH)
for h in ('may','giay'):
    g(f'F_thue_{h}',pc(dF(h,'2025-09','2026-08',24)),'%',f'{h}: tăng sang Mỹ trừ tăng sang nơi khác','9/2025–8/2026 so 9/2023–8/2024'); g(f'F_gia_{h}',pc(dF(h,'2023-09','2024-08',24)),'%',f'{h}: phép thử, ngày giả hai năm trước','9/2023–8/2024 so 9/2021–8/2022')
# ---- 39 G
I=pd.read_csv(D/'nhap_nguyen_lieu.csv'); ip=I.pivot_table(index=['nam','mat_hang'],columns='nuoc',values='nghin_usd',aggfunc='sum')
TQ='CHND Trung Hoa'
for y in (2024,2025,2026):
    x=ip.loc[y]
    if 'TỔNG' in x and x['TỔNG'].notna().all():
        g(f'G_vai_tq_{y}',100*x.loc['vải các loại',TQ]/x.loc['vải các loại','TỔNG'],'%','tỷ trọng Trung Quốc trong vải nhập',f'{y}' if y<2026 else '9 tháng 2026'); g(f'G_ba_nhom_tq_{y}',100*x[TQ].sum()/x['TỔNG'].sum(),'%','tỷ trọng Trung Quốc trong vải, sợi, phụ liệu nhập',f'{y}' if y<2026 else '9 tháng 2026'); g(f'G_vai_han_{y}',100*x.loc['vải các loại','Hàn Quốc']/x.loc['vải các loại','TỔNG'],'%','tỷ trọng Hàn Quốc trong vải nhập',f'{y}' if y<2026 else '9 tháng 2026')
nk=[z for z in ip.columns if z!='TỔNG']
for y in (2018,2026): g(f'G_vai_tq_nhom_{y}',100*ip.loc[(y,'vải các loại'),TQ]/ip.loc[(y,'vải các loại'),nk].sum(),'%','tỷ trọng Trung Quốc trong vải nhập từ 8 nước, khối có số (thiếu Đài Loan)',f'{y}' if y<2026 else '9 tháng 2026')
# ---- 39 H
LD=pd.read_csv(D/'det_may_thang.csv',dtype=str); LD=LD[LD.loai=='lao_dong']; LD['v']=LD.cot2.astype(float)-100; LD=LD.pivot_table(index='ky',columns='nganh',values='v'); LD.index=pd.PeriodIndex(LD.index,freq='M')
Vm=V.copy(); Vm.index=pd.PeriodIndex(Vm.index,freq='M'); Vm=Vm.reindex(pd.period_range('2018-01','2026-12',freq='M'))
def xt(h): 
    s=sum(Vm[(m,n)] for m in MH[h] for n in ('Mỹ','EU','Nhật Bản','Hàn Quốc','Ô-xtrây-li-a','CHND Trung Hoa','ASEAN')).rolling(3).sum(); return 100*(np.log(s)-np.log(s.shift(12)))
def GH(id,y,x,cach,tre=0):
    z=pd.concat([y,x.shift(tre)],axis=1).loc['2021-03':].dropna(); z.columns=['y','x']; m=sm.OLS(z.y,sm.add_constant(z.x)).fit(cov_type='HAC',cov_kwds=dict(maxlags=12)); ci=m.conf_int(.1).loc['x']
    g(id,m.params['x'],'% lao động cho mỗi 1% xuất khẩu',cach,f'{z.index[0]}–{z.index[-1]}',len(z),(ci[0],ci[1],'khoảng 90%, Newey–West 12 tháng'),f'R2 {m.rsquared:.2f}')
may,da,dt='Sản xuất trang phục','Sản xuất da và các sản phẩm có liên quan','Sản xuất sản phẩm điện tử, máy vi tính và sản phẩm quang học'
GH('H_may',LD[may],xt('may'),'lao động ngành may theo xuất khẩu dệt may'); GH('H_da',LD[da],xt('giay'),'lao động ngành da theo xuất khẩu giày')
GH('H_may_tre3',LD[may],xt('may'),'lao động may, xuất khẩu đi trước 3 tháng',3); GH('H_da_tre3',LD[da],xt('giay'),'lao động da, xuất khẩu đi trước 3 tháng',3)
GH('H_gia_nam_sau_may',LD[may],xt('may'),'phép thử: xuất khẩu một năm sau',-12); GH('H_gia_nam_sau_da',LD[da],xt('giay'),'phép thử: xuất khẩu một năm sau',-12)
if dt in LD: GH('H_gia_dien_tu',LD[dt],xt('may'),'phép thử: lao động điện tử theo xuất khẩu dệt may')
for k,n in (('may',may),('da',da)): 
    z=LD[n]; g(f'H_{k}_thang11',z.iloc[-1],'%',f'lao động {n} so cùng kỳ','1/11/2026'); i=z.loc['2022-10':'2024-03'].idxmin(); g(f'H_{k}_day_2023',z[i],'%',f'mức giảm lao động sâu nhất, {n}',str(i))
    print(z.tail(8).round(2).to_dict())
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(),so=KQ),open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
# ---- X: nghĩ ra sau khi thấy số
G0=len(KQ)
g('X_ba_lan_t11',100*(M['Ba Lan']['2026-11']/M['Ba Lan']['2025-11']-1),'%','khách Ba Lan tháng 11 so cùng kỳ','11/2026'); g('X_han_t11',100*(hq0['2026-11']/hq0['2025-11']-1),'%','khách Hàn Quốc tháng 11 so cùng kỳ','11/2026')
g('X_khong_nga',100*((tt[k6].sum()-ng[k6].sum())/(tt[k5].sum()-ng[k5].sum())-1),'%','tổng khách trừ Nga so cùng kỳ','1–11/2026')
TA=N.loc['TOTAL']; g('X_luot_2019',TA[2019]/1000,'triệu lượt','khách cả năm','2019'); g('X_luot_2025',TA[2025]/1000,'triệu lượt','khách cả năm','2025')
g('X_B_bo_ba_lan',*[pc(did(s1,['Hà Lan','Bỉ','Thụy Sỹ'],E)[0])],'%','B, bỏ Ba Lan','9/2025–8/2026',11,did(s1,['Hà Lan','Bỉ','Thụy Sỹ'],E)[1])
for h in ('may','giay'):
    tot=lambda n:c9(2026,h,n)
    g(f'X_{h}_my_ty',tot('Mỹ')/1e6,'tỷ USD',f'{h} sang Mỹ','9 tháng 2026'); g(f'X_{h}_eu_ty',tot('EU')/1e6,'tỷ USD',f'{h} sang EU','9 tháng 2026')
em=nm(2025,'may','EU')/1e6; g('X_may_eu_2025',em,'tỷ USD','dệt may sang EU','2025'); g('X_ty_le_eur1',100*1.38/em,'%','kim ngạch dệt may dùng mẫu EUR.1 (1,38 tỷ USD, bằng chứng Bộ Công Thương) chia dệt may sang EU','2025',ghi='dùng số 1,38 của bài Bộ Công Thương')
import openpyxl
wb=openpyxl.load_workbook(B.parent/'gdp/tai/thang/2026-11.xlsx',data_only=True)['14. XK tháng']; tg=None
for r in wb.iter_rows(values_only=True):
    v=[x for x in r if x is not None and str(x).strip()]
    if v and str(v[0]).strip().startswith(('Hàng dệt','Giày dép','TỔNG')): print(v)
    if v and str(v[0]).strip().startswith('Hàng dệt'): a=v; 
    if v and str(v[0]).strip().startswith('Giày dép'): b=v
for n,v in (('may',a),('giay',b)):
    g(f'X_{n}_11t',v[2]/1000,'tỷ USD',f'xuất khẩu {n} (tháng 11 ước tính)','1–11/2026'); g(f'X_{n}_11t_tang',v[-1]-100,'%',f'xuất khẩu {n} so cùng kỳ','1–11/2026'); g(f'X_{n}_t11_tang',v[-2]-100,'%',f'xuất khẩu {n} tháng 11 so cùng kỳ','11/2026')
g('X_giam_lao_dong_may',-10*KQ[[k['id'] for k in KQ].index('H_may')]['gia_tri'],'%','xuất khẩu giảm 10% đi cùng lao động may đổi bao nhiêu (nhân từ H_may)','2021–2026'); g('X_giam_lao_dong_da',-10*KQ[[k['id'] for k in KQ].index('H_da')]['gia_tri'],'%','như trên, ngành da','2021–2026')
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(),so=KQ),open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
