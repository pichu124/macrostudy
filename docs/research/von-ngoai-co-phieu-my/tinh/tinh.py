"""Tính thẻ 20, 21. python3 tinh/tinh.py -> ket-qua.json"""
import json,hashlib
from pathlib import Path
import numpy as np, pandas as pd
G=Path(__file__).resolve().parent.parent; D=G/'du-lieu'; S=[]
def ghi(i,v,dv,cach,ky,n=None,kc=None,kn=False,gc=None,k=3):
    S.append({'id':i,'gia_tri':round(float(v),k),'don_vi':dv,'cach':cach,'ky':ky,'n':n,'khong_chac':None if kc is None else {'thap':round(float(kc[0]),k),'cao':round(float(kc[1]),k),'kieu':'95%'},'dung_ket_noi':kn,**({'ghi_chu':gc} if gc else {})})
def ols(y,X):
    X=np.column_stack([np.ones(len(y)),X]); b=np.linalg.lstsq(X,y,rcond=None)[0]; return b,X,y-X@b
def nw(y,X,L):
    b,X,e=ols(y,X); Q=np.linalg.inv(X.T@X); u=X*e[:,None]; M=u.T@u
    for l in range(1,L+1): A=u[l:].T@u[:-l]; M+=(1-l/(L+1))*(A+A.T)
    V=Q@M@Q*len(y)/(len(y)-X.shape[1]); return b,np.sqrt(np.diag(V)),1-e.var()/y.var()
def bao(i,df,y,xs,ten,L,dv,cach,ky,he=1.):
    d=df[[y]+xs].dropna(); b,s,r=nw(d[y].values,d[xs].values,L)
    for j,(x,t) in enumerate(zip(xs,ten),1):
        if t is not None: ghi(f'{i}{t}',b[j]*he,dv[j-1] if isinstance(dv,list) else dv,cach,ky,len(d),(b[j]*he-1.96*s[j]*abs(he),b[j]*he+1.96*s[j]*abs(he)))
    return b,s,r,len(d)
def dich(df,y,xs,j,L0):
    """Dịch vòng cột xs[j]; trả về tỷ lệ độ lệch có |hệ số| >= thật"""
    d=df[[y]+xs].dropna(); Y=d[y].values; X=d[xs].values.copy(); b0=ols(Y,X)[0][j+1]; r=[]
    for k in range(L0,len(d)-L0):
        Z=X.copy(); Z[:,j]=np.roll(X[:,j],k); r.append(ols(Y,Z)[0][j+1])
    r=np.array(r); return b0,np.percentile(r,[2.5,97.5]),(abs(r)>=abs(b0)).mean()
# ---------- Thẻ 20
q=pd.read_csv(D/'quy_my.csv'); q['q']=q.quy
u=pd.read_csv(D/'usd_quy.csv'); m=q[['q','ls_fed']].merge(u[['quy','usd_rong','my_10y']].rename(columns={'quy':'q'}),on='q',how='left').set_index('q')
m['lu']=100*np.log(m.usd_rong); m['dF']=m.ls_fed.diff(4); m['dU']=m.lu.diff(4); m['dF_sau']=m.dF.shift(-4); m['dU_sau']=m.dU.shift(-4)
b=pd.read_csv(D/'bop_quy.csv',keep_default_na=False); b['q']=b.quy.str.replace('-',''); b['nam']=b.quy.str[:4].astype(int); b['trieu_usd']=b.trieu_usd.astype(float)
g=pd.read_csv(D/'gdp_nam.csv',keep_default_na=False); g['usd']=g.usd.astype(float); b=b.merge(g[['nuoc','nam','usd']],on=['nuoc','nam'],how='left'); b['y']=b.trieu_usd*1e6*4/b.usd*100
E=b[b.chuoi=='BFPLE_BP6_USD']; vn=b[(b.nuoc=='VN')&(b.chuoi=='BFPL_BP6_USD')].set_index('q')[['y','trieu_usd','nam']].join(m)
vq=vn[vn.index>='2007Q1'].copy()
dv=['điểm % GDP / +1 điểm lãi suất Fed trong 4 quý','điểm % GDP / +1% USD trong 4 quý']; T=['_fed','_usd']
bao('20A_chinh',vq,'y',['dF','dU'],T,4,dv,'vốn gián tiếp vào VN, % GDP quy năm; Newey-West 4','2007–2024')
bao('20A_rieng_fed',vq,'y',['dF'],[''],4,dv[0],'chỉ lãi suất Fed','2007–2024')
bao('20A_rieng_usd',vq,'y',['dU'],[''],4,dv[1],'chỉ USD','2007–2024')
bao('20A_bo_2007_2008',vq[vq.nam>2008],'y',['dF','dU'],T,4,dv,'bỏ 2007–2008','2009–2024')
bao('20A_tu_2010',vq[vq.nam>=2010],'y',['dF','dU'],T,4,dv,'từ 2010','2010–2024')
ve=E[E.nuoc=='VN'].set_index('q')[['y','nam']].join(m); bao('20A_rieng_co_phan',ve[ve.index>='2007Q1'],'y',['dF','dU'],T,4,dv,'riêng vốn cổ phần','2007–2014')
bao('Z20_sau',vq,'y',['dF_sau','dU_sau'],T,4,dv,'phép thử: Fed và USD của 4 quý SAU','2007–2024')
for j,t in enumerate(T):
    b0,ci,p=dich(vq,'y',['dF','dU'],j,8); ghi('Z20_dich_vong'+t,p,'tỷ lệ lần dịch vòng cho hệ số mạnh bằng số thật','dịch vòng từ 8 quý','2007–2024',None,None)
P=E[(E.nuoc!='VN')&(E.q>='2007Q1')].copy(); du=P.groupby('nuoc').y.count(); P=P[P.nuoc.isin(du[du>=60].index)]
lo,hi=P.y.quantile([.01,.99]); P['yc']=P.y.clip(lo,hi); P=P.merge(m.reset_index(),on='q')
def panel(P,xs,i,cach,ky):
    d=P[['nuoc','q','yc']+xs].dropna().copy(); d['y']=d.yc-d.groupby('nuoc').yc.transform('mean')
    for x in xs: d[x]=d[x]-d.groupby('nuoc')[x].transform('mean')
    X=d[xs].values; Y=d.y.values; Q=np.linalg.inv(X.T@X); be=Q@X.T@Y; e=Y-X@be
    s=pd.DataFrame(X*e[:,None]).groupby(d.q.values).sum(); s=s.sort_index().values; M=s.T@s
    for l in range(1,5): A=s[l:].T@s[:-l]; M+=(1-l/5)*(A+A.T)
    se=np.sqrt(np.diag(Q@M@Q))
    for k in range(len(xs)): ghi(i+T[k],be[k],dv[k],cach,ky,len(d),(be[k]-1.96*se[k],be[k]+1.96*se[k]),gc=f'{d.nuoc.nunique()} nước')
panel(P,['dF','dU'],'20B_nhieu_nuoc','vốn cổ phần vào nước mới nổi, cố định nước, sai số gộp theo quý (4 trễ)','2007–2025')
panel(P[P.nam>=2010],['dF','dU'],'20B_tu_2010','như trên, từ 2010','2010–2025')
panel(P,['dF_sau','dU_sau'],'Z20B_sau','phép thử: 4 quý SAU','2007–2024')
A6=E[E.nuoc.isin(['TH','ID','PH','MY','IN','KR'])]; tb=A6.pivot(index='q',columns='nuoc',values='y').mean(axis=1).rename('lang'); vl=vq.join(tb)
bao('20C_lang_gieng',vl,'y',['lang'],[''],4,'điểm % GDP / +1 điểm ở 6 nước','theo trung bình 6 nước châu Á','2007–2024'); d=vl[['y','lang']].dropna(); ghi('20C_tuong_quan',d.y.corr(d.lang),'tương quan','6 nước châu Á','2007–2024',len(d))
d=d[d.index>='2015Q1']; ghi('20C_tuong_quan_tu_2015',d.y.corr(d.lang),'tương quan','6 nước châu Á','2015–2024',len(d))
# 20D
nam=E.groupby(['nuoc','nam']).agg(t=('trieu_usd','sum'),n=('q','count'),y=('y','mean')).reset_index(); nam=nam[nam.n==4]
for c,ys in (('SA',range(2018,2025)),('KW',range(2016,2025))):
    kh=nam[~nam.nuoc.isin([c,'VN','SA','KW'])].groupby('nam').y.median()
    for y in ys:
        r=nam[(nam.nuoc==c)&(nam.nam==y)]
        if len(r): ghi(f'20D_{c}_{y}',r.t.iloc[0]/1000,'tỷ USD vốn cổ phần vào','cộng 4 quý',str(y),4,k=2); ghi(f'20D_{c}_{y}_hon_nuoc_khac',r.y.iloc[0]-kh[y],'điểm % GDP so với trung vị nước khác','cộng 4 quý',str(y),None,k=2)
# năm VN
w=pd.read_csv(D/'von_gian_tiep_rong_nam.csv').set_index('nam').usd
for y in range(2006,2026): ghi(f'20N_{y}',-w[y]/1e9,'tỷ USD, dương là vào','vốn gián tiếp ròng, World Bank, đổi dấu',str(y),k=1)
ghi('20N_2023_2025',-w[[2023,2024,2025]].sum()/1e9,'tỷ USD','cộng ba năm','2023–2025',k=1)
ghi('20N_2016_2019',-w[[2016,2017,2018,2019]].sum()/1e9,'tỷ USD','cộng bốn năm','2016–2019',k=1)
# 20E
k=pd.read_csv(D/'CHI_TREN_MAY_TAM_khoi_ngoai_ngay.csv',parse_dates=['ngay']).set_index('ngay'); x=pd.read_csv(D/'CHI_TREN_MAY_TAM_vnindex_ngay.csv',parse_dates=['ngay']).set_index('ngay')
k=k[k.mua>0]; k['r']=(k.mua-k.ban)/1e9; x['l']=100*np.log(x.dong_cua).diff(); j=k.join(x,how='inner'); j['truoc']=j.l.shift(1); j['sau']=j.l.shift(-1); j6=j[j.index>='2026-01-01']
K='Finhay, ngày'
for t,c in (('cung_ngay','l'),('ngay_sau','sau'),('ngay_truoc','truoc')): d=j6[['r',c]].dropna(); rr=d.r.corr(d[c]); z=np.arctanh(rr); s=1.96/np.sqrt(len(d)-3); ghi('20E_tq_'+t,rr,'tương quan mua ròng với % VN-Index',K,'2026',len(d),(np.tanh(z-s),np.tanh(z+s)),True); rk=d.r.rank().corr(d[c].rank()); ghi('20E_tq_hang_'+t,rk,'tương quan hạng',K,'2026',len(d),None,True)
ghi('20E_ban_rong_2026',j6.r.sum()/1000,'nghìn tỉ đồng, HOSE',K,'tới 24/12/2026',len(j6),None,True,k=1)
ghi('20E_ngay_ban_rong',(j6.r<0).mean()*100,'% số ngày bán ròng',K,'2026',len(j6),None,True,k=0)
b_=j6[j6.r<0]; ghi('20E_ngay_ban_ma_tang',(b_.l>0).mean()*100,'% ngày bán ròng mà chỉ số tăng',K,'2026',len(b_),None,True,k=0)
a_=j6[j6.r>0]; ghi('20E_ngay_mua_ma_tang',(a_.l>0).mean()*100,'% ngày mua ròng mà chỉ số tăng',K,'2026',len(a_),None,True,k=0)
ghi('20E_ty_trong',(j6.kl_mua_ban/(2*j6.khoi_luong)).mean()*100,'% khối lượng giao dịch',K,'2026',len(j6),None,True,k=1)
for t,o in j6.groupby(j6.index.month): ghi(f'20E_thang_{t:02d}',o.r.sum()/1000,'nghìn tỉ đồng mua ròng',K,f'{t}/2026',len(o),None,True,k=1); ghi(f'20E_thang_{t:02d}_chi_so',o.l.sum(),'% VN-Index',K,f'{t}/2026',len(o),None,True,k=1)
o=j6[j6.index>='2026-09-21']; ghi('20E_sau_nang_hang',o.r.sum()/1000,'nghìn tỉ đồng mua ròng',K,'21/9–24/12/2026',len(o),None,True,k=1)
o=j6[(j6.index>='2026-09-14')&(j6.index<='2026-09-18')]; ghi('20E_tuan_truoc_nang_hang',o.r.sum()/1000,'nghìn tỉ đồng mua ròng',K,'14–18/9/2026',len(o),None,True,k=1)
# ---------- Thẻ 21
s=pd.read_csv(D/'sp500_thang.csv'); s.index=pd.PeriodIndex(s.Date.str[:7],freq='M'); p=100*np.log(s.SP500); c=100*np.log(s['Consumer Price Index']); e=100*np.log(s.Earnings.where(s.Earnings>0)); R=s['Long Interest Rate']
e10=100*np.log(s['Real Earnings'].rolling(120).mean()); rp=100*np.log(s['Real Price']); re=100*np.log(s['Real Earnings'].where(s['Real Earnings']>0)); inf=c.diff(12)
d=pd.DataFrame({'p':p.diff(12),'R':R.diff(12),'e':e.diff(12),'rr':(R-inf).diff(12),'pe10':(rp-e10).diff(12),'inf':inf.diff(12)}); d['R_sau']=d.R.shift(-12); d['e_sau']=d.e.shift(-12); d['e']=d.e; d=d[(d.index>='1960-01')&(d.index<='2026-09')]
dv1=['% giá / +1 điểm lãi suất 10 năm','% giá / +1% lợi nhuận']; T1=['_ls','_ln']; no=lambda a,z:d[(d.index>=a)&(d.index<=z)]
def A21(i,df,xs,cach,ky,T=T1,y='p'): return bao(i,df,y,xs,T,12,dv1,cach,ky)
A21('21A_chinh',d,['R','e'],'Δ12 tháng, Newey-West 12','1960–9/2026')
A21('21A_1960_1999',no('1960-01','1999-12'),['R','e'],'như trên','1960–1999'); A21('21A_2000_2020',no('2000-01','2020-12'),['R','e'],'như trên','2000–2020'); A21('21A_2021_2026',no('2021-01','2026-09'),['R','e'],'như trên','2021–2026')
A21('21A_ls_thuc',d,['rr','e'],'lãi suất trừ CPI 12 tháng','1960–2026'); A21('21A_bo_2008_2010',d[(d.index<'2008-01')|(d.index>'2010-12')],['R','e'],'bỏ 2008–2010','1960–2026')
bao('21A_pe10',d,'pe10',['R'],['_ls'],12,'% P/E bình quân 10 năm / +1 điểm','vế trái là giá chia lợi nhuận 10 năm','1960–2026'); A21('21A_ln_sau',d,['R','e','e_sau'],'thêm lợi nhuận 12 tháng sau','1960–9/2025',['_ls','_ln','_ln_sau'][:2]+[None])
b1=bao('21A_ln_nam_sau',d.assign(x1=d.R,x2=d.e),'p',['x1','x2','e_sau'],[None,None,''],12,[None,None,'% giá / +1% lợi nhuận 12 tháng sau'],'giá hôm nay theo lợi nhuận năm sau','1960–9/2025')
A21('Z21_ls_sau',d,['R_sau','e'],'phép thử: lãi suất 12 tháng SAU','1960–9/2025',['',None])
for jj,t in enumerate(T1): b0,ci,pp=dich(d,'p',['R','e'],jj,24); ghi('Z21_dich_vong'+t,pp,'tỷ lệ lần dịch vòng cho hệ số mạnh bằng số thật','dịch vòng từ 24 tháng','1960–2026')
for h,L in ((60,60),(120,120)):
    for a,t in (('1960-01','1960'),('1881-01','1881')):
        o=pd.DataFrame({'p':rp.diff(h),'e':re.diff(h)}); o=o[(o.index>=a)&(o.index<='2026-09')].dropna(); bao(f'21B_{h//12}nam_tu_{t}',o,'p',['e'],[''],L,'% giá thực / +1% lợi nhuận thực',f'đổi {h//12} năm, Newey-West {L}',f'{t}–2026')
        if t=='1960': o2=o.copy(); o2['e']=np.roll(o.e.values,0); _,_,pp=dich(o,'p',['e'],0,24); ghi(f'Z21B_{h//12}nam_dich_vong',pp,'tỷ lệ lần dịch vòng cho hệ số mạnh bằng số thật','dịch vòng','1960–2026')
o=pd.DataFrame({'p':rp.diff(120),'e':re.diff(120)}); o=o[(o.index>='1960-01')&(o.index<='2026-09')&~((o.index>='2008-01')&(o.index<='2010-12'))&~((o.index>='2018-01')&(o.index<='2020-12'))].dropna(); bao('21B_10nam_bo_2008_2010',o,'p',['e'],[''],120,'% giá thực / +1% lợi nhuận thực','bỏ các mốc dính lợi nhuận 2008–2010','1960–2026')
def ts(a,z,ten):
    f=lambda c:100*(s[c][z]/s[c][a]-1); ghi(f'21C_{ten}_gia',f('SP500'),'%',f'{a} tới {z}, giá bình quân tháng',ten,k=1); ghi(f'21C_{ten}_ln',f('Earnings'),'%','lợi nhuận 12 tháng đã qua',ten,k=1)
    pe=lambda t:s.SP500[t]/s.Earnings[t]; ghi(f'21C_{ten}_pe',100*(pe(z)/pe(a)-1),'%','P/E',ten,k=1); ghi(f'21C_{ten}_pe_dau',pe(a),'lần','P/E',a,k=1); ghi(f'21C_{ten}_pe_cuoi',pe(z),'lần','P/E',z,k=1); ghi(f'21C_{ten}_ls',R[z]-R[a],'điểm','lãi suất 10 năm',ten,k=2)
for a,z,t in (('2025-12','2026-09','2026_9thang'),('2021-12','2022-12','2022'),('2019-12','2020-12','2020'),('2009-12','2019-12','2010_2019'),('1999-12','2009-12','2000_2009'),('1965-12','1981-12','1966_1981'),('2022-12','2025-12','2023_2025')): ts(a,z,t)
ghi('21C_dinh_10_2026',s.SP500['2026-10'],'điểm, bình quân tháng','tệp số','10/2026',k=0); ghi('21C_11_2026',s.SP500['2026-11'],'điểm, bình quân tháng','tệp số','11/2026',k=0); ghi('21C_10_11',100*(s.SP500['2026-11']/s.SP500['2026-10']-1),'%','bình quân tháng','10→11/2026',k=1)
ghi('21C_11_2026_so_12_2025',100*(s.SP500['2026-11']/s.SP500['2025-12']-1),'%','bình quân tháng','12/2025→11/2026',k=1); ghi('21C_pe10_9_2026',s.PE10['2026-11'],'lần','giá chia lợi nhuận bình quân 10 năm','11/2026',k=1); ghi('21C_pe10_dinh_1999',s.PE10['1999-12'],'lần','như trên','12/1999',k=1); ghi('21C_pe10_trung_vi',s.PE10['1960-01':].median(),'lần','trung vị','1960–2026',k=1)
v=pd.read_csv(D/'vnindex-thang-ifs.csv').set_index('thang').chi_so_2010_100; v.index=pd.PeriodIndex(v.index,freq='M'); z=pd.DataFrame({'v':100*np.log(v)}).join(p.rename('p')); z=z.assign(v=z.v.diff(3),p=z.p.diff(3)).dropna()
for t,o in (('chinh',z),('bo_2007_2009',z[(z.index<'2007-01')|(z.index>'2009-12')]),('tu_2010',z[z.index>='2010-01'])):
    _,_,r2,_=bao(f'21D_{t}',o,'v',['p'],[''],3,'% VN-Index / +1% S&P 500','Δ3 tháng, Newey-West 3','2001–2017'); ghi(f'21D_{t}_r2',100*r2,'% mức lên xuống đi cùng S&P 500','R bình phương','2001–2017',len(o),k=0)
f=pd.read_csv(G/'du-lieu/CHI_TREN_MAY_TAM_finhay_vnindex_cuoi_thang.csv').set_index('thang').dong_cua; f.index=pd.PeriodIndex(f.index,freq='M'); z=pd.DataFrame({'v':100*np.log(f)}).join(p.rename('p')); z=z.assign(v=z.v.diff(3),p=z.p.diff(3)).dropna(); b_,s_,r2,n_=bao('_x',z,'v',['p'],[None],3,'','',''); ghi('21K_2017_2026',b_[1],'% VN-Index / +1% S&P 500','Finhay, Δ3 tháng','2017–2026',n_,(b_[1]-1.96*s_[1],b_[1]+1.96*s_[1]),True); ghi('21K_r2',100*r2,'%','Finhay','2017–2026',n_,None,True,k=0)
# ---------- Thêm sau khi thấy kết quả (ghi ở phuong-phap-ghi-them.md)
sq=s.SP500.groupby(s.index.asfreq('Q').astype(str)).mean(); vq['dS']=(100*np.log(sq)).diff(4).reindex(vq.index)
bao('H20_sp500',vq,'y',['dF','dU','dS'],[None,None,''],4,[None,None,'điểm % GDP / +1% S&P 500 trong 4 quý'],'THÊM SAU: thêm S&P 500 vào 20A','2007–2024')
bao('H20_usd_khi_co_sp500',vq,'y',['dF','dU','dS'],[None,'',None],4,[None,'điểm % GDP / +1% USD trong 4 quý',None],'THÊM SAU: thêm S&P 500 vào 20A','2007–2024')
uq=u.set_index('quy').usd_rong
for y in ('2025Q1','2025Q4','2026Q1','2026Q2','2026Q3','2026Q4'): ghi(f'20U_{y}',100*(uq[y]/uq[str(int(y[:4])-1)+y[4:]]-1),'% chỉ số USD rộng so cùng quý năm trước','Fed H.10, bình quân quý',y,k=1)
for y in (2020,2021): ghi(f'20D_KW_{y}_so_du_bao',(nam[(nam.nuoc=='KW')&(nam.nam==y)].t.iloc[0]/1000)/3.5*100,'% của 3,5 tỉ USD IMF dự','chia',str(y),k=0)
gv=g[(g.nuoc=='VN')].set_index('nam').usd
ghi('20G_gdp_2025',gv[2025]/1e9,'tỷ USD','GDP Việt Nam, World Bank','2025',k=0)
for i in ('20A_chinh_usd','20A_rieng_co_phan_usd','20A_tu_2010_usd'): v_=[x['gia_tri'] for x in S if x['id']==i][0]; ghi('20G_usd5_'+i,v_*5/100*gv[2025]/1e9,'tỷ USD một năm khi USD +5%','hệ số nhân 5 nhân GDP 2025','quy đổi',k=1)
for t,(a,z_) in {'quy2':('2026-04','2026-06'),'quy3':('2026-07','2026-09'),'quy4':('2026-10','2026-12')}.items(): o=j6[a:z_]; ghi('20E_'+t,o.r.sum()/1000,'nghìn tỉ đồng mua ròng',K,t,len(o),None,True,k=1)
ghi('20E_2026_chi_so',100*(x.dong_cua.iloc[-1]/x.dong_cua[:'2025-12-31'].iloc[-1]-1),'% VN-Index',K,'31/12/2025→24/12/2026',None,None,True,k=1)
ghi('20E_dong_cua_cuoi',x.dong_cua.iloc[-1],'điểm',K,'24/12/2026',None,None,True,k=0)
ghi('20E_binh_quan_phien',j6.r.mean(),'tỉ đồng một phiên',K,'2026',len(j6),None,True,k=0)
ghi('21L_12_2025',R['2025-12'],'%','lãi suất 10 năm, bình quân tháng','12/2025',k=2); ghi('21L_9_2026',R['2026-09'],'%','lãi suất 10 năm','9/2026',k=2)
json.dump({'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':S},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    for r in S: print(r['id'],r['gia_tri'],r['khong_chac'] and (r['khong_chac']['thap'],r['khong_chac']['cao']) or '',r['n'] or '')
