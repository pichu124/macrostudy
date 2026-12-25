"""Tính thẻ 7 và thẻ 8 theo phuong-phap.md. Chạy: python3 tinh/tinh.py (dưới một phút). Ghi ket-qua.json."""
import hashlib,json
from pathlib import Path
import numpy as np,pandas as pd,statsmodels.api as sm
G=Path(__file__).resolve().parent.parent; D=G/'du-lieu'
S=[]
def r(x,n=2): return None if x is None or not np.isfinite(x) else round(float(x),n)
def ghi(id,v,dv,cach,ky,n,lo=None,hi=None,kieu=None,gc=None,nd=2):
    d={'id':id,'gia_tri':r(v,nd),'don_vi':dv,'cach':cach,'ky':ky,'n':int(n),'khong_chac':{'thap':r(lo,nd),'cao':r(hi,nd),'kieu':kieu},'dung_ket_noi':False}
    if gc: d['ghi_chu']=gc
    S.append(d)
x=pd.read_csv(D/'ifs-thang.csv'); x=x.pivot(index='thang',columns='chuoi',values='gia_tri')
x.index=pd.PeriodIndex(x.index,freq='M'); x=x.reindex(pd.period_range('1995-01','2025-12',freq='M'))
x['tien_gui']=x.tien_gui_khong_ky_han+x.chuan_tien
yoy=lambda s:(s/s.shift(12)-1)*100
x['td_yoy']=yoy(x.tin_dung_tu_nhan); x['tg_yoy']=yoy(x.tien_gui); x['G']=x.td_yoy-x.tg_yoy; x['lp']=yoy(x.cpi)
def ols(y,X,L):
    d=pd.concat([y.rename('y'),X],axis=1).dropna(); m=sm.OLS(d.y,sm.add_constant(d.drop(columns='y'))).fit(cov_type='HAC',cov_kwds={'maxlags':L}); return m,d
def tong(m,cot):
    R=np.array([1. if k in cot else 0. for k in m.params.index]); t=m.t_test(R); lo,hi=np.ravel(t.conf_int()); return float(np.ravel(t.effect)[0]),lo,hi,float(np.ravel(t.pvalue)[0])
def khoi(d,ham,L=12,B=2000,seed=7):
    g=np.random.default_rng(seed); n=len(d); o=[]
    for _ in range(B):
        i=np.concatenate([np.arange(s,s+L) for s in g.integers(0,n-L+1,int(np.ceil(n/L)))])[:n]; o.append(ham(d.iloc[i]))
    return np.percentile(o,[2.5,97.5])
def beta(d,k):
    A=np.column_stack([np.ones(len(d)),d.drop(columns='y').values]); b=np.linalg.lstsq(A,d.y.values,rcond=None)[0]; c=list(d.drop(columns='y').columns); return sum(b[1+c.index(j)] for j in k)
P=lambda a:pd.Period(a,'M')
# ---------- Thẻ 7
def bay_a(h,tu,den,bo=(),them=False,G_=None,ydung=None):
    y=(x.gui.shift(-h)-x.gui) if ydung is None else ydung
    X=pd.DataFrame({'G':x.G if G_ is None else G_,'truoc':x.gui-x.gui.shift(h)})
    if them: X['lp']=x.lp
    k=(x.index>=P(tu))&(x.index<=P(den)); k&=~np.isin(x.index.year,list(bo)); return ols(y[k],X[k],12)
dv7='điểm % lãi suất gửi / +10 điểm % chênh lệch'
def g7(id,m,d,cach,ky,gc=None):
    e,lo,hi,p=tong(m,['G']); ghi(id,e*10,dv7,cach,ky,len(d),lo*10,hi*10,'95% Newey–West 12',(gc+'; ' if gc else '')+f'p={p:.3f}')
m,d=bay_a(6,'2002-01','2023-11'); g7('7A_chinh_6thang',m,d,'đổi lãi suất gửi 6 tháng tới theo chênh lệch hôm nay','2002–2023')
lo,hi=khoi(d,lambda q:beta(q,['G'])); ghi('7A_chinh_khoi',m.params['G']*10,dv7,'như 7A, sai số lấy mẫu theo khối 12 tháng','2002–2023',len(d),lo*10,hi*10,'95% lấy mẫu lại theo khối')
for id,a in {'7A_3thang':(3,'2002-01','2023-11'),'7A_12thang':(12,'2002-01','2023-11'),'7A_bo2008':(6,'2002-01','2023-11',(2008,)),'7A_bo2008_2012':(6,'2002-01','2023-11',(2008,2009,2010,2011,2012)),'7A_truoc_2012':(6,'2002-01','2011-12'),'7A_tu_2012':(6,'2012-01','2023-11'),'7A_them_lam_phat':(6,'2002-01','2023-11',(),True)}.items():
    m,d=bay_a(*a); g7(id,m,d,'biến thể của 7A',a[1]+' – '+a[2])
k=(x.index>=P('2002-01'))&(x.index<=P('2023-11'))
m,d=ols((x.gui-x.gui.shift(6))[k],pd.DataFrame({'G':x.G-x.G.shift(6)})[k],12); g7('7B_doi_theo_doi',m,d,'đổi lãi suất 6 tháng theo đổi chênh lệch 6 tháng, cùng lúc','2002–2023')
m,d=bay_a(6,'2002-01','2023-11',ydung=x.my_chinh_sach.shift(-6)-x.my_chinh_sach); g7('7_gia_lai_suat_my',m,d,'phép thử phải ra số không: đoán lãi suất Mỹ','2002–2023')
m,d=ols((x.gui-x.gui.shift(6))[k],pd.DataFrame({'G':x.G.shift(-12)})[k],12); g7('7_gia_chenh_lech_nam_sau',m,d,'phép thử: chênh lệch 12 tháng sau với mức đổi đã qua','2002–2023')
q=pd.DataFrame({'G':x.G,'d':x.gui.shift(-6)-x.gui})[k].dropna(); a,b=q.G.quantile([1/3,2/3])
for ten,z in (('cao',q[q.G>=b]),('thap',q[q.G<=a])):
    for t2,v in (('tang',(z.d>=.25)),('dung',(z.d.abs()<.25)),('giam',(z.d<=-.25))): ghi(f'7C_{ten}_{t2}',v.mean()*100,'% số tháng','6 tháng sau khi chênh lệch thuộc phần ba '+ten+' nhất','2002–2023',len(z),gc=f'ngưỡng {b if ten=="cao" else a:.2f}',nd=0)
cao=q[q.G>=b]; nhom=(pd.Series(cao.index.astype('int64')).diff()>3).cumsum().values
for i,z in cao.groupby(nhom):
    ghi(f'7C_dot_{z.index[0]}_G',z.G.mean(),'điểm %','chênh lệch bình quân của đợt',f'{z.index[0]} – {z.index[-1]}',len(z)); ghi(f'7C_dot_{z.index[0]}_doi',z.d.mean(),'điểm %','lãi suất gửi đổi 6 tháng sau, bình quân các tháng trong đợt',f'{z.index[0]} – {z.index[-1]}',len(z))
# nhiều nước
w=pd.read_csv(D/'wb-nam.csv').pivot_table(index=['nuoc','nam'],columns='chuoi',values='gia_tri')
w=w.reindex(pd.MultiIndex.from_product([w.index.levels[0],range(1990,2026)],names=['nuoc','nam'])).copy(); g=w.groupby(level=0)
for c in('gui','vay'): w['d'+c]=g[c].diff()
w['tr']=g.dgui.shift(1) if 'dgui' in g.obj else w.groupby(level=0).dgui.shift(1)
w['GG']=(np.log(w.tin_dung_gdp)-np.log(w.tien_rong_gdp)).groupby(level=0).diff()*100
w['GG1']=w.groupby(level=0).GG.shift(1); w['GGs']=w.groupby(level=0).GG.shift(-1); w['dgs']=w.groupby(level=0).dgui.shift(-1)
w=w.reset_index(); lanh=(w.gui<=50)&(w.vay.fillna(0)<=50)&(w.dgui.abs()<=15)&(w.dvay.fillna(0).abs()<=15)
def bang(y,cot,loc):
    z=w[loc][['nuoc','nam',y]+cot].dropna(); z=z.groupby('nuoc').filter(lambda t:len(t)>=8); v=z[[y]+cot].copy()
    for _ in range(60):
        v=v-v.groupby(z.nuoc).transform('mean'); v=v-v.groupby(z.nam).transform('mean')
    m=sm.OLS(v[y],v[cot]).fit(cov_type='cluster',cov_kwds={'groups':z.nuoc.astype('category').cat.codes}); return m,len(z),z.nuoc.nunique()
gg=lanh&(w.GG.abs()<=50)&(w.GG1.abs().fillna(0)<=50)
m,n,nn=bang('dgui',['GG','GG1'],gg); e,lo,hi,p=tong(m,['GG','GG1']); ghi('7D_nhieu_nuoc',e*10,dv7,'bảng nước theo năm, hiệu ứng nước và năm, chênh lệch năm nay và năm trước','1991–2025',n,lo*10,hi*10,'95% gộp theo nước',f'{nn} nước; p={p:.3f}')
m,n,nn=bang('dgui',['GGs'],gg&(w.GGs.abs()<=50)); e,lo,hi,p=tong(m,['GGs']); ghi('7D_gia_nam_sau',e*10,dv7,'phép thử: chênh lệch năm sau','1991–2025',n,lo*10,hi*10,'95% gộp theo nước',f'{nn} nước; p={p:.3f}')
# ---------- Thẻ 8
dv8='điểm % lãi suất vay / +1 điểm % lãi suất gửi'
dL,dDx=x.vay.diff(),x.gui.diff()
def tam_a(K,tu='2002-01',den='2023-12',bo=(),y=None,sau=0):
    X=pd.DataFrame({f'k{i}':dDx.shift(i) for i in range(-sau,K+1)}); k=(x.index>=P(tu))&(x.index<=P(den))&~np.isin(x.index.year,list(bo)); return ols((dL if y is None else y)[k],X[k],6)
def g8(id,m,d,cot,cach,ky,gc=''):
    e,lo,hi,p=tong(m,cot); ghi(id,e,dv8,cach,ky,len(d),lo,hi,'95% Newey–West 6',f'{gc}p={p:.3f}')
m,d=tam_a(6)
for K in(0,1,3,6): g8(f'8A_chinh_{K}thang',m,d,[f'k{i}' for i in range(K+1)],f'cộng dồn tới {K} tháng, mô hình 6 độ trễ','2002–2023')
lo,hi=khoi(d,lambda q:beta(q,[f'k{i}' for i in range(7)])); ghi('8A_chinh_khoi',tong(m,[f'k{i}' for i in range(7)])[0],dv8,'như 8A 6 tháng, sai số theo khối','2002–2023',len(d),lo,hi,'95% lấy mẫu lại theo khối')
for id,K,a in(('8A_3tre',3,{}),('8A_12tre',12,{}),('8A_bo2008',6,{'bo':(2008,)}),('8A_bo2008_2009',6,{'bo':(2008,2009)}),('8A_truoc_2012',6,{'den':'2011-12'}),('8A_tu_2012',6,{'tu':'2012-01'})):
    m,d=tam_a(K,**a); g8(id,m,d,[f'k{i}' for i in range(K+1)],'biến thể của 8A',str(a) if a else '2002–2023')
m,d=tam_a(6,sau=3); g8('8_gia_lai_gui_thang_sau',m,d,['k-1','k-2','k-3'],'phép thử: lãi suất gửi 1–3 tháng sau','2002–2023')
m,d=tam_a(6,y=x.my_vay.diff()); g8('8_gia_lai_vay_my',m,d,[f'k{i}' for i in range(7)],'phép thử: lãi suất vay của Mỹ','2002–2021')
# lên/xuống
X=pd.DataFrame({**{f'l{i}':dDx.clip(lower=0).shift(i) for i in range(7)},**{f'x{i}':dDx.clip(upper=0).shift(i) for i in range(7)}})
for ten,tu,den in(('',"2002-01","2023-12"),('_tu_2012',"2012-01","2023-12")):
    k=(x.index>=P(tu))&(x.index<=P(den)); m,d=ols(dL[k],X[k],6)
    for a,b in(('l','len'),('x','xuong')):
        for K in(1,3,6): g8(f'8A_{b}_{K}thang{ten}',m,d,[f'{a}{i}' for i in range(K+1)],'tách lúc lãi gửi '+('tăng' if a=='l' else 'giảm'),tu+' – '+den)
    R=np.array([1. if c[0]=='l' else -1. if c[0]=='x' else 0. for c in m.params.index]); t=m.t_test(R); lo,hi=np.ravel(t.conf_int()); ghi('8A_len_tru_xuong'+ten,float(np.ravel(t.effect)[0]),dv8,'hiệu hai tổng 6 tháng: lên trừ xuống',tu+' – '+den,len(d),lo,hi,'95% Newey–West 6',f'p={float(np.ravel(t.pvalue)[0]):.3f}')
# đường dài
for ten,tu in(('8B_duong_dai','2002-01'),('8B_duong_dai_tu_2012','2012-01')):
    k=(x.index>=P(tu))&(x.index<=P('2023-12')); d=pd.DataFrame({'y':x.vay,'D':x.gui})[k].dropna(); m=sm.OLS(d.y,sm.add_constant(d.D)).fit(cov_type='HAC',cov_kwds={'maxlags':12}); lo,hi=m.conf_int().loc['D']; ghi(ten,m.params['D'],dv8,'so mức: vay theo gửi',tu+' – 2023-12',len(d),lo,hi,'95% Newey–West 12')
    e=(x.vay-m.params['const']-m.params['D']*x.gui); m2,d2=ols(dL[k],pd.DataFrame({'e':e.shift(1),'dD':dDx,'dL1':dL.shift(1)})[k],6); a=m2.params['e']; lo,hi=m2.conf_int().loc['e']
    ghi(ten.replace('duong_dai','khep_moi_thang'),-a*100,'% khoảng lệch được khép mỗi tháng','mô hình sửa sai số',tu+' – 2023-12',len(d2),-hi*100,-lo*100,'95% Newey–West 6',f'p={m2.pvalues["e"]:.3f}',nd=0)
    if 0<-a<1: ghi(ten.replace('duong_dai','nua_duong'),np.log(.5)/np.log(1+a),'tháng','số tháng để khép nửa khoảng lệch',tu+' – 2023-12',len(d2),nd=1)
    from statsmodels.tsa.stattools import adfuller; ghi(ten+'_adf_p',adfuller(e[k].dropna())[1],'p','phần dư có dừng không (p nhỏ là dừng; bảng chuẩn, còn dễ dãi)',tu+' – 2023-12',int(e[k].notna().sum()))
# từng đợt
s=x.gui['2002-01':'2023-12'].dropna(); dinh=[]; huong=0; cao_=thap_=s.index[0]
for t in s.index:   # cao_ và thap_ là đỉnh, đáy tạm từ lần đảo chiều trước
    if s[t]>s[cao_]: cao_=t
    if s[t]<s[thap_]: thap_=t
    if huong<=0 and s[t]-s[thap_]>=1.5: dinh.append(thap_); huong=1; cao_=t
    elif huong>=0 and s[cao_]-s[t]>=1.5: dinh.append(cao_); huong=-1; thap_=t
cuc=cao_ if huong>0 else thap_
dinh.append(cuc); dinh=sorted(set(dinh)); ty={'len':[],'xuong':[]}
def gan(se,t):
    for j in range(4):
        if t+j in se.index and np.isfinite(se.get(t+j,np.nan)): return se[t+j]
    z=se[:t].dropna(); return z.iloc[-1]
for a,b in zip(dinh,dinh[1:]):
    if abs(s[b]-s[a])<2: continue
    v=(gan(x.vay,b+3)-x.vay[a])/(s[b]-s[a]); h='len' if s[b]>s[a] else 'xuong'; ty[h].append(v)
    ghi(f'8C_{a}_{b}',v,dv8,f'đợt {h}: gửi {s[a]:.2f} → {s[b]:.2f}; vay {x.vay[a]:.2f} → {gan(x.vay,b+3):.2f} (3 tháng sau)',f'{a} – {b}',1)
for h in ty: ghi(f'8C_trung_vi_{h}',np.median(ty[h]),dv8,'trung vị các đợt '+h,'2002–2023',len(ty[h]),min(ty[h]),max(ty[h]),'nhỏ nhất – lớn nhất')
al=ty['len']+ty['xuong']; ghi('8C_trung_vi',np.median(al),dv8,'trung vị mọi đợt','2002–2023',len(al),min(al),max(al),'nhỏ nhất – lớn nhất')
# nhiều nước
w['dt']=w.groupby('nuoc').dgui.shift(1); w['ds']=w.groupby('nuoc').dgui.shift(-1)
z8=lanh&w.vay.notna()&(w.dt.abs().fillna(0)<=15)
m,n,nn=bang('dvay',['dgui','dt'],z8)
e,lo,hi,p=tong(m,['dgui','dt']); ghi('8D_nhieu_nuoc',e,dv8,'bảng nước theo năm: năm nay cộng năm trước','1991–2025',n,lo,hi,'95% gộp theo nước',f'{nn} nước; p={p:.3f}')
e,lo,hi,p=tong(m,['dgui']); ghi('8D_nhieu_nuoc_nam_dau',e,dv8,'riêng năm đầu','1991–2025',n,lo,hi,'95% gộp theo nước')
m,n,nn=bang('dvay',['dgui','dt','ds'],z8&(w.ds.abs()<=15)); e,lo,hi,p=tong(m,['ds']); ghi('8D_gia_nam_sau',e,dv8,'phép thử: lãi gửi năm sau','1991–2025',n,lo,hi,'95% gộp theo nước',f'p={p:.3f}')
# 2025–2026
h=pd.read_csv(D/'nhnn-lai-suat-binh-quan.csv').set_index('ky'); gi=lambda k,c:(h.loc[k,c+'_thap']+h.loc[k,c+'_cao'])/2
dg=gi('2026-09','gui_6_12')-gi('2025-05','gui_6_12'); dv=gi('2026-09','vay')-gi('2025-05','vay')
ghi('8E_gui_2025_2026',dg,'điểm %','giữa khoảng lãi suất gửi 6–12 tháng','công bố 6/2025 → tháng 9/2026',2); ghi('8E_vay_2025_2026',dv,'điểm %','giữa khoảng lãi suất vay, nợ cũ và mới','công bố 6/2025 → tháng 9/2026',2)
ghi('8E_ty_le',dv/dg,dv8,'giữa khoảng NHNN công bố','công bố 6/2025 → tháng 9/2026',2,gc='nhóm ngân hàng được tính đổi tên giữa hai kỳ')
a=gi('2025-05','gui_6_12')-gi('2024-08','gui_6_12'); b=gi('2025-05','vay')-gi('2024-08','vay'); ghi('8E_gui_2024_2025',a,'điểm %','giữa khoảng lãi suất gửi 6–12 tháng','8/2024 → công bố 6/2025',2); ghi('8E_vay_2024_2025',b,'điểm %','giữa khoảng lãi suất vay','8/2024 → công bố 6/2025',2)
c=pd.read_csv(D/'nso-tin-dung-huy-dong.csv').set_index('toi_ngay')
for t in c.index: ghi('7E_chenh_'+t,c.tin_dung[t]-c.huy_dong[t],'điểm %','tín dụng trừ huy động, từ đầu năm','tới '+t,1)
# ví dụ vay nhà: 1 tỉ, 20 năm, trả đều
def tra(P0,ls,n): i=ls/1200; return P0*i/(1-(1+i)**-n)
def con(P0,ls,n,t): i=ls/1200; return P0*(1+i)**t-tra(P0,ls,n)*((1+i)**t-1)/i
for ud,sau in((9,12),(9,14.3),(9,15.5),(6.5,10)):
    th=24 if ud==6.5 else 12; a=tra(1000,ud,240); b=tra(con(1000,ud,240,th),sau,240-th); q=f'{ud}_{sau}'
    ghi('8F_dau_'+q,a,'triệu đồng/tháng','vay 1 tỉ, 20 năm, trả đều, trong ưu đãi',f'{ud}%',1,nd=2); ghi('8F_sau_'+q,b,'triệu đồng/tháng',f'sau {th} tháng ưu đãi',f'{sau}%',1,nd=2); ghi('8F_tang_'+q,(b/a-1)*100,'%','mức trả tăng',q,1,nd=0)
# ---------- Thêm SAU khi thấy kết quả (xem phuong-phap-ghi-them.md)
for t in ('2008-01','2008-08','2009-02','2021-10','2022-07','2023-02','2023-12'): ghi('Z_gui_'+t,x.gui[P(t)],'%/năm','lãi suất gửi IMF',t,1); ghi('Z_vay_'+t,x.vay[P(t)],'%/năm','lãi suất vay IMF',t,1)
for t in ('2008-04','2008-09','2021-10','2022-07','2022-10','2023-10'): ghi('Z_G_'+t,x.G[P(t)],'điểm %','chênh lệch tín dụng – tiền gửi so cùng kỳ',t,1)
dP=x.vn_tai_cap_von.diff()
for ten,tu in (('Z8_them_lai_dieu_hanh','2002-01'),('Z8_them_lai_dieu_hanh_tu_2012','2012-01')):
    X=pd.DataFrame({**{f'k{i}':dDx.shift(i) for i in range(7)},**{f'p{i}':dP.shift(i) for i in range(7)}}); k=(x.index>=P(tu))&(x.index<=P('2023-12')); m,d=ols(dL[k],X[k],6); g8(ten,m,d,[f'k{i}' for i in range(7)],'8A thêm lãi suất tái cấp vốn',tu+' – 2023-12'); g8(ten+'_phan_dieu_hanh',m,d,[f'p{i}' for i in range(7)],'phần đi theo lãi suất tái cấp vốn, khi lãi gửi đứng yên',tu+' – 2023-12')
k=(x.index>=P('2002-01'))&(x.index<=P('2023-11')); X=pd.DataFrame({'G':x.G,'truoc':x.gui-x.gui.shift(6),'p':x.vn_tai_cap_von.shift(-6)-x.vn_tai_cap_von}); m,d=ols((x.gui.shift(-6)-x.gui)[k],X[k],12); g7('Z7_them_lai_dieu_hanh',m,d,'7A thêm mức đổi lãi suất tái cấp vốn cùng 6 tháng','2002–2023')
X=pd.DataFrame({f'k{i}':dDx.shift(i) for i in range(7)}); k=(x.index>=P('2002-01'))&(x.index<=P('2023-12'))&(x.index!=P('2015-01')); m,d=ols(dL[k],X[k],6); g8('Z8_bo_2015_01',m,d,list(X.columns),'8A bỏ tháng 1/2015, lúc chuỗi vay nhảy bậc','2002–2023')
ghi('Z8_thong_doc',0.99/1.42,dv8,'Thống đốc nêu: gửi tăng 1,42, vay tăng 0,99','2026, nêu ngày 31/10/2026',1)
# ---------- Thêm sau lượt SOÁT độc lập (mã R; xem phuong-phap-ghi-them.md)
kb=next(z for z in S if z['id']=='8A_chinh_khoi')
for a,b in (('thap','cận dưới'),('cao','cận trên')): ghi('8A_chinh_khoi_'+a,kb['khong_chac'][a],dv8,b+' khoảng 95% của 8A_chinh_khoi','2002–2023',kb['n'])
m,d=tam_a(6,tu='2015-02'); g8('R8_tu_2_2015',m,d,[f'k{i}' for i in range(7)],'8A chỉ từ 2/2015','2015-02 – 2023-12')
yen=(dP.abs().rolling(7).sum()==0)&(x.index>=P('2002-01'))&(x.index<=P('2023-12')); X=pd.DataFrame({f'k{i}':dDx.shift(i) for i in range(7)}); m,d=ols(dL[yen],X[yen],6); g8('R8_dieu_hanh_dung_yen',m,d,list(X.columns),'8A, chỉ các tháng lãi suất tái cấp vốn không đổi suốt 7 tháng','2002–2023')
k=(x.index>=P('2012-01'))&(x.index<=P('2023-12')); X=pd.DataFrame({f'p{i}':dP.shift(i) for i in range(7)})
for a,y in (('gui',dDx),('vay',dL)):
    m,d=ols(y[k],X[k],6); e,lo,hi,p=tong(m,list(X.columns)); ghi('R_dieu_hanh_sang_'+a,e,'điểm % / +1 điểm % lãi suất tái cấp vốn','cộng dồn 6 tháng','2012–2023',len(d),lo,hi,'95% Newey–West 6',f'p={p:.3f}')
z=pd.concat([x.gui.diff(6),x.vn_tai_cap_von.diff(6)],axis=1)['2012-01':'2023-12'].dropna(); ghi('R_tuong_quan_gui_dieu_hanh',z.corr().iloc[0,1],'hệ số tương quan','đổi 6 tháng của lãi gửi và lãi tái cấp vốn','2012–2023',len(z))
tai=[]
for a,b in zip(dinh,dinh[1:]):
    if abs(s[b]-s[a])>=2: tai.append((x.vay[b]-x.vay[a])/(s[b]-s[a])); ghi(f'R8C_tai_dinh_{a}_{b}',tai[-1],dv8,'như 8C nhưng đo lãi vay ngay tháng lãi gửi đạt đỉnh/đáy',f'{a} – {b}',1)
ghi('R8C_tai_dinh_trung_vi',np.median(tai),dv8,'trung vị sáu đợt, đo ngay tại đỉnh/đáy','2002–2023',len(tai),min(tai),max(tai),'nhỏ nhất – lớn nhất')
for t,a,b in (('1_6',(3.2,4.0),(4.1,4.6)),('12_24',(4.8,6.0),(6.2,7.8))): ghi('R8E_ky_han_'+t,dv/((sum(b)-sum(a))/2),dv8,'như 8E nhưng lấy tiền gửi kỳ hạn '+t.replace('_','–')+' tháng','công bố 6/2025 → tháng 9/2026',2)
q=pd.DataFrame({'G':x.G,'d':x.gui.shift(-6)-x.gui})['2002-01':'2023-11'].dropna(); q2=q[q.G>=q.G.quantile(2/3)]; q2=q2[(q2.index<P('2011-01'))|(q2.index>P('2012-02'))]; ghi('R7C_cao_tang_bo_cham_tran',(q2.d>=.25).mean()*100,'% số tháng','7C, phần ba cao nhất, bỏ 1/2011–2/2012 vì chạm trần 14%','2002–2023',len(q2),nd=0)
c14=x.gui['2011-02':'2012-02']; ghi('R_so_thang_dung_14',int((c14.sub(14).abs()<.005).sum()),'tháng','số tháng lãi suất gửi IMF đúng 14,00','2011-02 – 2012-02',len(c14),nd=0)
json.dump({'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':S},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
import sys
for s_ in S if '--in' in sys.argv else []: print(s_['id'],s_['gia_tri'],s_['khong_chac']['thap'],s_['khong_chac']['cao'],'n',s_['n'],s_.get('ghi_chu',''),s_['cach'][:70] if s_['id'].startswith('8C') else '')
