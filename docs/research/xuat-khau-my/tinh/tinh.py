"""Tính lại mọi số của thẻ 9 từ du-lieu/*.csv. python3 tinh/tinh.py (dưới một phút)."""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
G=Path(__file__).resolve().parents[1]; D=G/'du-lieu'; rng=np.random.default_rng(9)
x=pd.read_csv(D/'xuat_khau_nuoc_mat_hang.csv'); x['t']=x.nam*12+x.thang-1
C=['Xơ, sợi dệt các loại','Vải mành, vải kỹ thuật khác','Túi xách, ví, vaili, mũ & ô dù','Thủy tinh và các sản phẩm từ thủy tinh','Sản phẩm từ chất dẻo','Sản phẩm mây, tre, cói và thảm','Sản phẩm gốm sứ','Sản phẩm nội thất từ chất liệu khác gỗ','Nguyên phụ liệu dệt, may, da, giầy','Máy ảnh, máy quay phim và linh kiện','Hải sản','Hàng dệt may','Giấy và các sản phẩm từ giấy','Giầy dép các loại','Gỗ và sản phẩm gỗ','Đồ chơi, dụng cụ thể thao và bộ phận','Bánh kẹo và các sản phẩm từ ngũ cốc','Gạo']
M1,M2='Máy vi tính và linh kiện','Điện thoại các loại và linh kiện'
N=['Cà phê','Chè','Hạt tiêu','Hạt điều']; MM='Máy móc thiết bị dụng cụ phụ tùng khác'
K=['EU','Nhật Bản','Hàn Quốc','Ô-xtrây-li-a']; US='Mỹ'
so=[]
def ghi(id,v,dv,cach,ky,n,kc=None,note=None):
    r=dict(id=id,gia_tri=round(float(v),4),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=kc or {"thap":None,"cao":None,"kieu":"không tính"},dung_ket_noi=False)
    if note: r['ghi_chu']=note
    so.append(r); print(id,r['gia_tri'],dv,'' if not kc else (round(kc['thap'],2),round(kc['cao'],2)),note or '')
piv=x.pivot_table(index=['mat_hang','nuoc'],columns='t',values='nghin_usd',aggfunc='sum').fillna(0)
def tong(mh,nc,thang):
    mh=[mh] if isinstance(mh,str) else mh; nc=[nc] if isinstance(nc,str) else nc
    ix=[(a,b) for a in mh for b in nc if (a,b) in piv.index]
    return piv.loc[ix,thang].to_numpy().sum() if ix else 0.
def ky(a,b): # 'yyyy-mm' tới 'yyyy-mm'
    f=lambda s:int(s[:4])*12+int(s[5:])-1
    return list(range(f(a),f(b)+1))
def dln(mh,nc,P,goc):
    nen=[goc*12+t%12 for t in P]          # đúng các tháng đó của năm gốc
    b,a=tong(mh,nc,P),tong(mh,nc,nen)
    return np.log(b/a) if a>0 and b>0 else np.nan
pc=lambda l:100*(np.exp(l)-1)
def D_(mh,P,goc,my=US,k=K): return dln(mh,my,P,goc)-dln(mh,k,P,goc)
def boc(ds,P,goc,my=US,k=K,B=2000):
    nen=[goc*12+t%12 for t in P]
    A=np.array([[tong(m,my,P),tong(m,my,nen),tong(m,k,P),tong(m,k,nen)] for m in ds])
    r=[]
    for _ in range(B):
        s=A[rng.integers(0,len(A),len(A))].sum(0); r.append(np.log(s[0]/s[1])-np.log(s[2]/s[3]))
    return {"thap":round(pc(np.percentile(r,2.5)),2),"cao":round(pc(np.percentile(r,97.5)),2),"kieu":"bốc lại mặt hàng, 95%"}
n24=ky('2024-01','2024-12')
C=[m for m in C if tong(m,US,n24)/12>=1000]; print(len(C),'mặt hàng chịu thuế')
GD={'P':('2025-08','2026-09'),'P1':('2025-04','2025-07'),'P2':('2025-08','2025-12'),'P3':('2026-03','2026-07'),'P4':('2026-08','2026-09')}
dv='% sang Mỹ so với cùng hàng sang EU, Nhật, Hàn, Úc'
for g,(a,b) in GD.items():
    P=ky(a,b); kk=f'{a}..{b} so cùng tháng 2024'
    ghi(f'T1_{g}_chiu_thue',pc(D_(C,P,2024)),dv,'hai lần hiệu, gộp trị giá',kk,len(C),boc(C,P,2024))
    v=np.array([D_(m,P,2024) for m in C]); v=v[np.isfinite(v)]; se=v.std(ddof=1)/len(v)**.5
    ghi(f'T1_{g}_chiu_thue_tb',pc(v.mean()),dv,'hai lần hiệu, trung bình mặt hàng',kk,len(v),{"thap":round(pc(v.mean()-2.12*se),2),"cao":round(pc(v.mean()+2.12*se),2),"kieu":"95% giữa các mặt hàng"})
    ghi(f'T1_{g}_chiu_thue_trung_vi',pc(np.median(v)),dv,'hai lần hiệu, trung vị',kk,len(v),note=f'{int((v<0).sum())}/{len(v)} mặt hàng âm')
    ghi(f'T1_{g}_so_mat_hang_am',(v<0).sum(),f'trên {len(v)} mặt hàng','đếm',kk,len(v))
    for t,m in (('may_tinh',M1),('dien_thoai',M2),('may_moc',MM),('nong_san_mien',N)): ghi(f'T1_{g}_{t}',pc(D_(m,P,2024)),dv,'hai lần hiệu',kk,1 if isinstance(m,str) else len(m))
    ghi(f'T2_{g}',pc(D_(C,P,2024)-D_(M2,P,2024)),'% hàng chịu thuế so với điện thoại','ba lần hiệu',kk,len(C)+1)
    ghi(f'T3_{g}',pc(D_(M1,P,2024)-D_(M2,P,2024)),'% máy tính so với điện thoại','ba lần hiệu',kk,2)
    for t,m in (('chiu_thue',C),('may_tinh',M1),('dien_thoai',M2),('may_moc',MM),('nong_san_mien',N),('det_may','Hàng dệt may'),('giay','Giầy dép các loại'),('go','Gỗ và sản phẩm gỗ'),('hai_san','Hải sản'),('do_choi','Đồ chơi, dụng cụ thể thao và bộ phận')):
        ghi(f'S_{g}_{t}_my',pc(dln(m,US,P,2024)),'% so cùng tháng 2024, sang Mỹ','so thẳng',kk,1); ghi(f'S_{g}_{t}_khac',pc(dln(m,K,P,2024)),'% so cùng tháng 2024, sang EU, Nhật, Hàn, Úc','so thẳng',kk,1)
for t,m in (('det_may','Hàng dệt may'),('giay','Giầy dép các loại'),('go','Gỗ và sản phẩm gỗ'),('hai_san','Hải sản'),('do_choi','Đồ chơi, dụng cụ thể thao và bộ phận')):
    ghi(f'T1_P_{t}',pc(D_(m,ky(*GD['P']),2024)),dv,'hai lần hiệu','8/2025-9/2026',1)
P=ky(*GD['P'])
k2=['EU','Nhật Bản','Hàn Quốc','Ô-xtrây-li-a']
for bo in k2: ghi('T1_P_bo_'+{'EU':'eu','Nhật Bản':'nhat','Hàn Quốc':'han','Ô-xtrây-li-a':'uc'}[bo],pc(D_(C,P,2024,k=[c for c in k2 if c!=bo])),dv,'bỏ một nước so sánh','8/2025-9/2026',len(C))
for m in ('Hàng dệt may','Gỗ và sản phẩm gỗ','Giầy dép các loại'): ghi('T1_P_bo_hang_'+{'H':'det_may','G':'go'}[m[0]] if m[1]!='i' else 'T1_P_bo_hang_giay',pc(D_([c for c in C if c!=m],P,2024)),dv,'bỏ một mặt hàng','8/2025-9/2026',len(C)-1)
ghi('T1_P_goc_2023',pc(D_(C,P,2023)),dv,'gốc 2023 thay 2024','8/2025-9/2026',len(C),boc(C,P,2023))
# phép thử số không
G1=ky('2023-08','2024-09'); ghi('G1_chiu_thue',pc(D_(C,G1,2022)),dv,'ngày giả','8/2023-9/2024 so 2022',len(C),boc(C,G1,2022))
ghi('G1_may_tinh',pc(D_(M1,G1,2022)),dv,'ngày giả','8/2023-9/2024 so 2022',1); ghi('G1_dien_thoai',pc(D_(M2,G1,2022)),dv,'ngày giả','8/2023-9/2024 so 2022',1)
ghi('G2_eu',pc(D_(C,P,2024,my='EU',k=K[1:])),'% sang EU so với Nhật, Hàn, Úc','nước giả','8/2025-9/2026 so 2024',len(C),boc(C,P,2024,my='EU',k=K[1:]))
# T3 hồi quy, T4
v=pd.read_csv(D/'my_vi_mo.csv')
q=lambda c:(lambda s:s.set_index(pd.PeriodIndex(s.ky,freq='Q')).gia_tri)(v[v.chuoi==c])
inv=q('BEA/NIPA-T50305/B935RC-Q'); pce=q('BEA/NIPA-T20303/DGDSRA-Q')
def quy(m,nc):
    s=piv.loc[[(m,b) for b in ([nc] if isinstance(nc,str) else nc)]].sum(); s.index=pd.PeriodIndex([f'{t//12}-{t%12+1:02d}' for t in s.index],freq='M')
    return s.groupby(s.index.asfreq('Q')).sum()
def hq(y,X,id,dv,ky_,note=None,lag=4):
    d=pd.concat([y.rename('y'),X],axis=1).dropna(); r=sm.OLS(d.y,sm.add_constant(d.drop(columns='y'))).fit(cov_type='HAC',cov_kwds={'maxlags':lag})
    for c in X.columns:
        lo,hi=r.conf_int().loc[c]; ghi(id if len(X.columns)==1 else f'{id}_{c}',r.params[c],dv,'hồi quy, Newey-West',f'{ky_} ({d.index.min()}..{d.index.max()})',len(d),{"thap":round(lo,3),"cao":round(hi,3),"kieu":"95%"},note)
    return r
d4=lambda s:(np.log(s)-np.log(s.shift(4,freq='Q').reindex(s.index)))
mt=quy(M1,US); dt=quy(M2,US); mtk=quy(M1,K)
hq(d4(mt),d4(inv).rename('b').to_frame(),'T3_hoiquy_my','% xuất khẩu máy tính sang Mỹ / +1% đầu tư máy tính của Mỹ, 4 quý','2021Q1-2026Q3')
hq(d4(mtk),d4(inv).rename('b').to_frame(),'T3_hoiquy_nuoc_khac','% máy tính sang EU, Nhật, Hàn, Úc / +1% đầu tư máy tính của Mỹ','2021Q1-2026Q3')
hq(d4(dt),d4(inv).rename('b').to_frame(),'T3_hoiquy_dien_thoai','% điện thoại sang Mỹ / +1% đầu tư máy tính của Mỹ','2021Q1-2026Q3')
def imf(c):
    s=v[v.chuoi=='IMF/DOT/M.US.TMG_CIF_USD.'+c].copy(); s.index=pd.PeriodIndex(s.ky,freq='M'); g=s.gia_tri.groupby(s.index.asfreq('Q')); r=g.sum()[g.count()==3]; return r
vn,cn,al=imf('VN'),imf('CN'),imf('W00')
def cat(s,a,b): return s[(s.index>=pd.Period(a))&(s.index<=pd.Period(b))]
Y=cat(d4(vn),'2002Q1','2025Q1'); X=d4(pce).rename('b').to_frame(); e='% nhập từ Việt Nam / +1% tiêu dùng hàng hóa thật của Mỹ, 4 quý'
hq(Y,X,'T4_chinh',e,'2002Q1-2025Q1'); hq(cat(Y,'2002Q1','2019Q4'),X,'T4_toi_2019',e,'2002Q1-2019Q4')
hq(cat(Y,'2010Q1','2025Q1'),X,'T4_tu_2010',e,'2010Q1-2025Q1'); hq(Y[(Y.index<pd.Period('2008Q1'))|(Y.index>pd.Period('2010Q4'))],X,'T4_bo_2008_2010',e,'bỏ 2008-2010')
hq(Y,d4(al).rename('b').to_frame(),'T4_tong_nhap_khau','% nhập từ Việt Nam / +1% tổng nhập khẩu của Mỹ, 4 quý','2002Q1-2025Q1')
hq(Y,pd.concat([d4(pce).rename('nay'),d4(pce).shift(-4,freq=None).rename('nam_sau')],axis=1),'G3',e,'2002Q1-2025Q1')
for t,a,b in (('2009','2009Q1','2009Q4'),('2023','2023Q1','2023Q4')):
    ghi(f'T4_dot_{t}_vn',pc(np.log(cat(vn,a,b).sum()/vn[[p-4 for p in cat(vn,a,b).index]].sum())),'% nhập khẩu Mỹ từ Việt Nam, cả năm','so thẳng',t,1)
    ghi(f'T4_dot_{t}_tieu_dung',pc(np.log(cat(pce,a,b).mean()/pce[[p-4 for p in cat(pce,a,b).index]].mean())),'% tiêu dùng hàng hóa thật của Mỹ, cả năm','so thẳng',t,1)
# T5 chia phần
a,b=ky('2024-01','2024-09'),ky('2026-01','2026-09'); T=tong('TONG',US,b)-tong('TONG',US,a)
ghi('T5_tong_2024_9t',tong('TONG',US,a)/1e6,'tỷ USD','cộng','9 tháng 2024',9); ghi('T5_tong_2026_9t',tong('TONG',US,b)/1e6,'tỷ USD','cộng','9 tháng 2026',9); ghi('T5_tang',100*T/tong('TONG',US,a),'%','so thẳng','9 tháng 2026 so 2024',9)
P25=ky('2025-01','2025-09'); ghi('T5_tang_2025_2026',100*(tong('TONG',US,b)/tong('TONG',US,P25)-1),'%','so thẳng','9 tháng 2026 so 2025',9)
ghi('T5_tong_2025',tong('TONG',US,ky('2025-01','2025-12'))/1e6,'tỷ USD','cộng','2025',12); ghi('T5_tong_2024',tong('TONG',US,n24)/1e6,'tỷ USD','cộng','2024',12)
for t,m in (('may_tinh',M1),('dien_thoai',M2),('may_moc',MM),('chiu_thue',C),('nong_san_mien',N),('det_may','Hàng dệt may'),('giay','Giầy dép các loại'),('go','Gỗ và sản phẩm gỗ'),('hai_san','Hải sản')):
    ghi(f'T5_gop_{t}',100*(tong(m,US,b)-tong(m,US,a))/T,'% của mức tăng sang Mỹ','chia phần','9 tháng 2026 so 2024',9)
    ghi(f'T5_tytrong_{t}',100*tong(m,US,b)/tong('TONG',US,b),'% xuất khẩu sang Mỹ','chia phần','9 tháng 2026',9); ghi(f'T5_tytrong24_{t}',100*tong(m,US,a)/tong('TONG',US,a),'% xuất khẩu sang Mỹ','chia phần','9 tháng 2024',9)
    ghi(f'T5_ty_usd_{t}',tong(m,US,b)/1e6,'tỷ USD','cộng','9 tháng 2026',9); ghi(f'T5_ty_usd24_{t}',tong(m,US,a)/1e6,'tỷ USD','cộng','9 tháng 2024',9)
# T7
# ---- PHẦN THÊM SAU KHI ĐÃ XEM KẾT QUẢ (xem phuong-phap-ghi-them.md) ----
DC='Đồ chơi, dụng cụ thể thao và bộ phận'
ghi('X_P_bo_do_choi',pc(D_([c for c in C if c!=DC],P,2024)),dv,'thêm sau: bỏ đồ chơi','8/2025-9/2026 so cùng tháng 2024',len(C)-1,boc([c for c in C if c!=DC],P,2024))
ghi('X_P_bo_do_choi_go',pc(D_([c for c in C if c not in (DC,'Gỗ và sản phẩm gỗ')],P,2024)),dv,'thêm sau: bỏ đồ chơi và gỗ','8/2025-9/2026 so cùng tháng 2024',len(C)-2)
H232=[('thep','Sắt thép các loại'),('sp_thep','Sản phẩm từ sắt thép'),('xe_phu_tung','Phương tiện vận tải và phụ tùng'),('sp_cao_su','Sản phẩm từ cao su'),('day_dien','Dây điện và dây cáp điện')]
P_=ky('2025-08','2026-09')
for t,m in H232:
    ghi(f'X_P_{t}',pc(D_(m,P_,2024)),dv,'thêm sau: hàng Mục 232','8/2025-9/2026 so cùng tháng 2024',1); ghi(f'X_P_{t}_my',pc(dln(m,US,P_,2024)),'% so cùng tháng 2024, sang Mỹ','thêm sau','8/2025-9/2026',1)
ix4=lambda s:d4(s).rename('b').to_frame(); thuc=q('BEA/NIPA-T50306/B935RX-Q')
hq(cat(d4(mt),'2021Q1','2025Q4'),ix4(inv),'X_ai_toi_2025','% xuất khẩu máy tính sang Mỹ / +1% đầu tư máy tính của Mỹ, 4 quý','thêm sau')
hq(d4(mt),ix4(thuc),'X_ai_thuc','% xuất khẩu máy tính sang Mỹ / +1% đầu tư máy tính của Mỹ (đã bỏ giá), 4 quý','thêm sau')
hq(d4(mt),pd.concat([d4(inv).rename('dau_tu'),d4(pce).rename('tieu_dung')],axis=1),'X_ai_hai_bien','% xuất khẩu máy tính sang Mỹ / +1%, 4 quý','thêm sau')
tg=quy('TONG',US); hq(d4(tg),ix4(pce),'X_nhu_cau_2021_2026','% xuất khẩu sang Mỹ (Việt Nam ghi) / +1% tiêu dùng hàng hóa thật của Mỹ','thêm sau')
hq(d4(tg)-0,pd.concat([d4(pce).rename('tieu_dung'),d4(inv).rename('dau_tu')],axis=1),'X_tong_hai_bien','% xuất khẩu sang Mỹ / +1%, 4 quý','thêm sau')
ch=quy(C[0],US)*0
for m in C: ch=ch+quy(m,US)
hq(d4(ch),ix4(pce),'X_nhu_cau_hang_thue','% hàng chịu thuế sang Mỹ / +1% tiêu dùng hàng hóa thật của Mỹ','thêm sau')
for t,s in (('tieu_dung',pce),('dau_tu_may_tinh',inv)): ghi(f'X_hien_nay_{t}',pc(d4(s).iloc[-1]),'% so cùng quý năm trước, Mỹ','so thẳng',str(s.index[-1]),1)
ghi('X_hien_nay_may_tinh_my',pc(d4(mt).iloc[-1]),'% so cùng quý năm trước, máy tính sang Mỹ','so thẳng',str(mt.index[-1]),1)
nam=lambda s,y:s[s.index.year==y].sum()
for c,s in (('vn',vn),('cn',cn)): ghi(f'X_2019_my_nhap_{c}',100*(nam(s,2019)/nam(s,2018)-1),'% 2019 so 2018, Mỹ ghi','so thẳng','2019',1)
ghi('X_chenh_ghi_2024',100*(v[(v.chuoi=='IMF/DOT/M.US.TMG_CIF_USD.VN')&v.ky.str.startswith('2024')].gia_tri.sum()/1e3/(tong('TONG',US,n24)/1e6)-1),'% Mỹ ghi cao hơn Việt Nam ghi','so hai nguồn','2024',12)
tam=ky('2025-01','2025-03'); ghi('X_quy1_2025_chiu_thue',pc(D_(C,tam,2024)),dv,'thêm sau: trước khi có thuế','1-3/2025 so cùng tháng 2024',len(C),boc(C,tam,2024))
for th in ky('2025-01','2026-09'): ghi(f'X_thang_{th//12}-{th%12+1:02d}',pc(D_(C,[th],2024)),dv,'từng tháng','so cùng tháng 2024',len(C))
n=pd.read_csv(D/'nhap_khau_nuoc_mat_hang.csv'); n['t']=n.nam*12+n.thang-1
f=lambda mh,nc,P:n[(n.mat_hang==mh)&(n.nuoc==nc)&n.t.isin(P)].nghin_usd.sum()/1e6
MT='Máy vi tính, sp điện tử và linh kiện'
for nc,t in (('CHND Trung Hoa','trung_quoc'),('Hàn Quốc','han')):
    for P_,y in ((a,'2024'),(b,'2026')): ghi(f'T7_nhap_may_tinh_{t}_{y}',f(MT,nc,P_),'tỷ USD, 9 tháng','cộng',y,9)
for p,y in ((a,'2024'),(b,'2026')): ghi(f'T7_xuat_may_tinh_my_{y}',tong(M1,US,p)/1e6,'tỷ USD, 9 tháng','cộng',y,9)
for a_,b_,t in (('2024-01','2024-05','2024'),('2025-01','2025-05','2025')):
    for c in ('VN','CN'):
        s=v[(v.chuoi=='IMF/DOT/M.US.TMG_CIF_USD.'+c)&(v.ky>=a_)&(v.ky<=b_)]; ghi(f'T7_my_nhap_{c.lower()}_5t_{t}',s.gia_tri.sum()/1e3,'tỷ USD, 5 tháng, Mỹ ghi','cộng',t,5)
s=v[(v.chuoi=='IMF/DOT/M.US.TMG_CIF_USD.VN')&v.ky.str.startswith('2024')]; ghi('T8_my_ghi_2024',s.gia_tri.sum()/1e3,'tỷ USD, Mỹ ghi, gồm cước','cộng','2024',12)
bang=[dict(mat_hang=m,my_pct=pc(dln(m,US,P,2024)),nuoc_khac_pct=pc(dln(m,K,P,2024)),hieu_pct=pc(D_(m,P,2024)),my_2024_trieu_usd=tong(m,US,n24)/1e3) for m in C+[M1,M2,MM]+N]
bg=pd.DataFrame(bang).round(1); bg.to_csv(D/'bang_mat_hang_P.csv',index=False); print(bg.to_string())
# Thêm sau lượt soát: sức mua có đứng vững khi bỏ hai cú sốc không; làm đúng phương pháp (bỏ 2008-2009); phần riêng của Mỹ trong AI
_y=lambda *n: Y[~Y.index.year.isin(n)]
hq(_y(2008,2009),X,'T4_bo_2008_2009',e,'bỏ 2008-2009, đúng như phương pháp ghi')
hq(_y(2008,2009,2010,2020,2021),X,'X_bo_hai_cu_soc',e,'thêm sau: bỏ 2008-2010 và 2020-2021')
hq(_y(2008,2009,2020,2021),X,'X_bo_hai_cu_soc_hep',e,'thêm sau: bỏ 2008-2009 và 2020-2021')
hq(_y(2020,2021),X,'X_bo_2020_2021',e,'thêm sau: bỏ 2020-2021')
hq(cat(Y,'2010Q1','2019Q4'),X,'X_2010_2019',e,'thêm sau: 2010-2019')
_d=pd.concat([Y.rename('y'),X],axis=1).dropna(); ghi('X_r2_suc_mua',_d.corr().iloc[0,1]**2,'phần biến động được giải thích (0 tới 1)','R bình phương của T4_chinh','2002Q1-2025Q1',len(_d))
hq(d4(mt)-d4(mtk),d4(inv).rename('b').to_frame(),'X_ai_rieng_my','% máy tính sang Mỹ hơn sang nơi khác / +1% đầu tư máy tính của Mỹ, 4 quý','thêm sau')
# Thêm sau: đầu khoảng sai số của cách chính (để ghi mức độ), và phần giá trị ở lại Việt Nam
for i_,g_ in (('T4_chinh','T4_chinh_95'),('T3_hoiquy_my','T3_hoiquy_my_95')):
    r_=next(s_ for s_ in so if s_['id']==i_)
    for d_ in ('thap','cao'): ghi(f'{g_}_{d_}',r_['khong_chac'][d_],r_['don_vi'],f'đầu {d_} của khoảng 95% của {i_}',r_['ky'],r_['n'])
gdp=pd.read_csv(D/'gdp_wb.csv').set_index('nam').gdp_usd
ghi('X_xk_my_gdp_2024',100*tong('TONG',US,n24)*1e3/gdp[2024],'% GDP','xuất khẩu sang Mỹ (Việt Nam ghi) chia GDP của World Bank','2024',1)
json.dump({"phuong_phap_sha256":hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),"so":so},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
