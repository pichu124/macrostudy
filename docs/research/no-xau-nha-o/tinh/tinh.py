import json,hashlib,warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings('ignore')
G=Path(__file__).resolve().parent.parent; D=G/'du-lieu'; so=[]
def ghi(id,v,dv,cach,ky,n,lo=None,hi=None,kieu='khoảng 95%',note=None,nd=3):
    x=dict(id=id,gia_tri=round(float(v),nd),don_vi=dv,cach=cach,ky=ky,n=int(n),khong_chac=dict(thap=None if lo is None else round(float(lo),nd),cao=None if hi is None else round(float(hi),nd),kieu=kieu if lo is not None else 'không tính'),dung_ket_noi=False)
    if note: x['ghi_chu']=note
    so.append(x)
def dm(df,cols,fes):  # khu hieu ung co dinh bang lap
    z=df[cols].astype(float).copy()
    for _ in range(200):
        old=z.values.copy()
        for f in fes: z=z-z.groupby(df[f]).transform('mean')
        if np.abs(z.values-old).max()<1e-10: break
    return z
def hq(df,y,x,fes,cum):
    df=df.dropna(subset=[y,x]).copy()
    df=df[df.groupby(fes[0])[y].transform('size')>1]
    z=dm(df,[y,x],fes)
    m=sm.OLS(z[y],z[[x]])
    if len(cum)==1: r=m.fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(df[cum[0]])[0]})
    else: r=m.fit(cov_type='cluster',cov_kwds={'groups':np.column_stack([pd.factorize(df[c])[0] for c in cum])})
    k=sum(df[f].nunique()-1 for f in fes if f not in cum)+1; n=len(df); c=np.sqrt((n-1)/max(n-1-k,1))
    b,s=r.params.iloc[0],r.bse.iloc[0]*c
    from scipy.stats import t; q=t.ppf(.975,min(df[f].nunique() for f in cum)-1)
    return b,b-q*s,b+q*s,n,df[fes[0]].nunique(),(df[y].max(),)
# ---------- A
w=pd.read_csv(D/'wb-no-xau-tin-dung.csv').pivot_table(index=['nuoc','nam'],columns='chuoi',values='gia_tri').reset_index()
def khung(p,x,npl,mn,cat):
    ds=[]
    for c,g in p.groupby('nuoc'):
        g=g.set_index('nam').reindex(range(1995,2026))
        if g[npl].notna().sum()<mn: continue
        o=pd.DataFrame({'nuoc':c,'nam':g.index,'N':g[npl].values,'X':(g[x]-g[x].shift(3)).values})
        n=g[npl]
        for h in range(1,6): o[f'y{h}']=(n.shift(-h)-n).where((n<=40)&(n.shift(-h)<=40)).values
        o['pl']=(n.shift(3)-n.shift(5)).where((n.shift(3)<=40)&(n.shift(5)<=40)).values
        ds.append(o)
    d=pd.concat(ds); d.loc[d.X.abs()>cat,'X']=np.nan; return d
d=khung(w[w.nam<=2024],'tin_dung_gdp','no_xau',8,50)
# them sau khi thay phep thu so khong hong (xem phuong-phap-ghi-them.md)
def chay2(d,ten,mo):
    for h in range(1,6):
        e=d.dropna(subset=[f'y{h}','X','N','pl']); e=e[e.groupby('nuoc').nuoc.transform('size')>1]
        z=dm(e,[f'y{h}','X','N','pl'],['nuoc','nam']); m=sm.OLS(z[f'y{h}'],z[['X','N','pl']]).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(e.nuoc)[0]})
        n=len(e);c=np.sqrt((n-1)/(n-3-e.nam.nunique())); from scipy.stats import t; q_=t.ppf(.975,e.nuoc.nunique()-1); b=m.params['X'];u=q_*m.bse['X']*c
        ghi(f'{ten}-h{h}',b*10,'điểm % nợ xấu cho mỗi +10 điểm tín dụng/GDP trong 3 năm',mo+f' Nợ xấu {h} năm sau. {e.nuoc.nunique()} nước.',f'{e.nam.min()}-{e.nam.max()}',n,(b-u)*10,(b+u)*10,note='Làm thêm sau khi đã thấy kết quả.')
import urllib.request
fn=D/'wb-nhom-thu-nhap.csv'
if not fn.exists():
    j=json.load(urllib.request.urlopen('https://api.worldbank.org/v2/country?format=json&per_page=400',timeout=60))[1]
    pd.DataFrame([(q['id'],q['incomeLevel']['value'],'World Bank','https://api.worldbank.org/v2/country') for q in j],columns=['nuoc','nhom','nguon','dia_chi']).to_csv(fn,index=False)
tn=pd.read_csv(fn).set_index('nuoc').nhom
def chay(d,ten,mo,he=10,dv='điểm % nợ xấu cho mỗi +10 điểm tín dụng/GDP trong 3 năm'):
    for h in list(range(1,6))+['pl']:
        y='pl' if h=='pl' else f'y{h}'
        b,l,u,n,c,_=hq(d,y,'X',['nuoc','nam'],['nuoc'])
        ghi(f'{ten}-{"gia" if h=="pl" else "h"+str(h)}',b*he,dv,mo+(' Phép thử phải ra số không: nợ xấu đổi trước đợt tín dụng.' if h=='pl' else f' Nợ xấu {h} năm sau.')+f' {c} nước.',f'{int(d.dropna(subset=[y,"X"]).nam.min())}-{int(d.dropna(subset=[y,"X"]).nam.max())}',n,l*he,u*he)
chay(d,'a1','Hồi quy nhiều nước, hiệu ứng nước và năm, sai số gom theo nước.')
chay(d[d.nuoc.map(tn)!='High income'],'a1-moinoi','Như a1, bỏ nước thu nhập cao.')
chay(d[~d.nam.between(2005,2008)],'a1-bo0508','Như a1, bỏ t = 2005-2008.')
chay2(d,'a1-them','Như a1, thêm hai biến: mức nợ xấu năm t và thay đổi nợ xấu trước đợt tín dụng.')
f=pd.read_csv(D/'imf-fsi-nam.csv').pivot_table(index=['nuoc','nam'],columns='chuoi',values='gia_tri').reset_index()
for x,t in [('FSRR_PT','nhao'),('FSCR_PT','thuongmai')]:
    e=khung(f,x,'FSANL_PT',6,50); e=e[e.nuoc.isin(e.dropna(subset=['X']).nuoc)]
    chay(e,'a2-'+t,f'Như a1, biến giải thích là đổi 3 năm của {x}.',1,'điểm % nợ xấu cho mỗi +1 điểm tỷ trọng vay bất động sản trong 3 năm')
# ---------- B
q=pd.read_csv(D/'eu-nha-o-quy.csv'); q=q[q.chuoi.isin(['ban','gia'])].pivot_table(index=['nuoc','quy'],columns='chuoi',values='gia_tri').reset_index()
q['t']=pd.PeriodIndex(q.quy.str.replace('-',''),freq='Q')
r=pd.read_csv(D/'eu-lai-vay-nha-thang.csv'); r=r[r.ma.str.contains(r'A2C\.A\.')]
r=r[~((r.nuoc=='BG')&r.ma.str.contains('EUR'))&~((r.nuoc=='HR')&r.ma.str.contains('HRK'))]
r['t']=pd.PeriodIndex(r.thang,freq='M').asfreq('Q'); g=r.groupby(['nuoc','t']).gia_tri.agg(['mean','size']); g=g[g['size']==3]['mean'].rename('lai').reset_index()
ds=[]
for c in sorted(set(q[q.ban.notna()].nuoc)&set(g.nuoc)):
    ix=pd.period_range('2003Q1','2026Q3',freq='Q')
    a=q[q.nuoc==c].set_index('t').reindex(ix); l=g[g.nuoc==c].set_index('t').lai.reindex(ix); R=l-l.shift(4)
    o=pd.DataFrame({'nuoc':c,'t':ix,'ban':a.ban.values,'gia':a.gia.values,'gb':100*np.log(a.ban/a.ban.shift(4)).values,'gg':100*np.log(a.gia/a.gia.shift(4)).values})
    for k in range(7): o[f'r{k}']=R.shift(k).values
    o['rf']=R.shift(-4).values; ds.append(o)
E=pd.concat(ds); E['quy']=E.t.astype(str); E1=E[~E.quy.between('2020Q1','2021Q4')]
E1=E1[E1.gb.notna()]  # cung mau cho so ban va gia
for y,ty in [('gb','ban'),('gg','gia')]:
    for fes,tf in [(['nuoc'],'b1'),(['nuoc','quy'],'b1-quy')]:
        for k in list(range(7))+['f']:
            b,l,u,n,c,_=hq(E1,y,f'r{k}',fes,['nuoc','quy'])
            ghi(f'{tf}-{ty}-{"gia-nam-sau" if k=="f" else "k"+str(k)}',b,'% so cùng kỳ cho mỗi +1 điểm lãi suất vay mua nhà',('Số nhà bán' if ty=='ban' else 'Giá nhà')+' so cùng kỳ, '+('phép thử phải ra số không: lãi suất năm sau' if k=='f' else f'lãi suất đổi {k} quý trước')+f'; {c} nước; hiệu ứng '+' và '.join(fes)+'; bỏ 2020-2021; sai số gom theo nước và quý.','2006-2025',n,l,u)
dn=[]
for c,a in E.groupby('nuoc'):
    a=a.set_index('t'); s=a.ban.rolling(4).sum(); p=a.gia
    res=[c]
    for z in (s,p):
        w0=z['2021Q1':'2022Q4']
        if w0.notna().sum()<8: res+=[None,None,np.nan]; continue
        tp=w0.idxmax(); aft=z[tp:tp+8]; td=aft.idxmin(); res+=[tp,td,100*(aft.min()/w0.max()-1)]
    lo=a.r0['2022Q1':'2023Q4'].max(); dn.append(res+[lo])
T=pd.DataFrame(dn,columns=['nuoc','dinh_ban','day_ban','giam_ban','dinh_gia','day_gia','giam_gia','lai_tang_max']); T.to_csv(D/'eu-dinh-day-2022.csv',index=False)
T=T.dropna(); 
ghi('b2-giam-ban',T.giam_ban.median(),'%','Trung vị các nước: tổng 4 quý số nhà bán, từ đỉnh (2021-2022) tới đáy trong 8 quý sau.','2021-2024',len(T),T.giam_ban.min(),T.giam_ban.max(),'nước thấp nhất và cao nhất',nd=1)
ghi('b2-giam-gia',T.giam_gia.median(),'%','Trung vị các nước: giá nhà danh nghĩa, từ đỉnh tới đáy trong 8 quý sau.','2021-2024',len(T),T.giam_gia.min(),T.giam_gia.max(),'nước thấp nhất và cao nhất',nd=1)
kd=lambda a,b:np.array([(x-y).n for x,y in zip(a,b)])
co=T[(T.giam_gia<0)&(T.giam_ban<0)]
dd=kd(co.day_gia,co.day_ban); pp=kd(T.dinh_gia,T.dinh_ban)
ghi('b2-cach-day',np.median(dd),'quý (dương: số bán chạm đáy trước giá)','Đáy giá trừ đáy số bán, chỉ các nước có cả hai cùng giảm.','2021-2024',len(co),dd.min(),dd.max(),'nước thấp nhất và cao nhất',nd=1)
ghi('b2-cach-dinh',np.median(pp),'quý (dương: số bán quay đầu trước giá)','Đỉnh giá trừ đỉnh số bán.','2021-2024',len(T),pp.min(),pp.max(),'nước thấp nhất và cao nhất',nd=1)
ghi('b2-so-nuoc-truoc',int((pp>0).sum()),'nước','Số nước mà số bán quay đầu trước giá.','2021-2024',len(T),nd=0)
ghi('b2-so-nuoc-day-truoc',int((dd>0).sum()),'nước','Số nước mà số bán chạm đáy trước giá, trong các nước cả hai cùng giảm.','2021-2024',len(co),nd=0)
ghi('b2-so-nuoc-gia-khong-giam',int((T.giam_gia>=0).sum()),'nước','Số nước giá nhà không giảm dù số bán giảm.','2021-2024',len(T),nd=0)
# them: cua so day 12 quy thay vi 8 (8 quy cat cut nhieu nuoc)
k1=[]
for c,a in E.groupby('nuoc'):
    a=a.set_index('t'); z,p=a.ban.rolling(4).sum(),a.gia
    if z['2021Q1':'2022Q4'].notna().sum()<8: continue
    f1=lambda x:(lambda tp:(x[tp:tp+12].idxmin(),x[tp:tp+12].min()/x[tp]-1))(x['2021Q1':'2022Q4'].idxmax())
    (b1,g1),(b2,g2)=f1(z),f1(p); k1.append((c,b1,g1,b2,g2))
k1=[x for x in k1 if x[2]<0 and x[4]<0]; dd=np.array([(x[3]-x[1]).n for x in k1])
ghi('b2-them-cach-day',np.median(dd),'quý (dương: số bán chạm đáy trước giá)','Như b2-cach-day nhưng tìm đáy trong 12 quý.','2021-2025',len(k1),dd.min(),dd.max(),'nước thấp nhất và cao nhất',note='Làm thêm sau khi đã thấy kết quả.',nd=1)
ghi('b2-them-so-nuoc-day-truoc',int((dd>0).sum()),'nước','Như b2-so-nuoc-day-truoc, đáy trong 12 quý.','2021-2025',len(k1),note='Làm thêm sau khi đã thấy kết quả.',nd=0)
# ---------- C
v=pd.read_csv(D/'vn-giao-dich-quy.csv').set_index('quy').so_giao_dich
def yoy(a,b): return 100*(v[a]/v[b]-1)
ck=[]
for y in range(2022,2027):
    for k in range(1,5):
        a,b=f'{y}Q{k}',f'{y-1}Q{k}'
        if a in v and b in v: ghi(f'c-gd-{a.lower()}',yoy(a,b),'%','Giao dịch căn hộ và nhà ở riêng lẻ so cùng quý năm trước, tính từ bảng vn-giao-dich-quy.csv.',a,2,nd=1); ck.append(a)
ghi('c-gd-2023-2022',100*(v['2023Q3']/v['2022Q3']-1),'%','Quý 3/2023 so quý 3/2022.','2022Q3-2023Q3',2,nd=1)
t=pd.read_csv(D/'vn-tin-dung-bds.csv').set_index('ma').gia_tri
ghi('c-mua-nha-2025',t['tong_202512']-t['kd_202512'],'triệu tỷ đồng','Tổng dư nợ bất động sản trừ phần kinh doanh, 31/12/2025.','31/12/2025',2,nd=2)
ghi('c-no-xau-bds-2024',100*t['noxau_bds_202412']/(t['tong_202512']/1.3624*1e6),'%','Nợ xấu bất động sản 80.515 tỷ chia dư nợ suy ra từ 4,74 triệu tỷ và mức tăng 36,24%.','31/12/2024',3,note='Hai nguồn khác nhau, phạm vi có thể lệch.',nd=2)
# them sau loi soat doc lap; khoang = lam tron cua cac so goc
a,b,c_,d_=t['kd_202608'],t['kd_202512'],t['tong_202608'],t['tong_202512']
ghi('c-kd-2026-08',100*(a/b-1),'%','Dư nợ kinh doanh bất động sản 31/8/2026 so 31/12/2025.','31/12/2025-31/8/2026',2,100*(a/(b+.005)-1),100*(a/(b-.005)-1),'do làm tròn số gốc','Hai số cùng tên gọi "dư nợ tín dụng đối với hoạt động kinh doanh bất động sản" nhưng ở hai văn bản khác nhau; không văn bản nào nêu định nghĩa.',1)
ghi('c-mua-nha-2026-08',100*((c_-a)/(d_-b)-1),'%','Phần còn lại (tổng trừ kinh doanh) 31/8/2026 so 31/12/2025.','31/12/2025-31/8/2026',4,100*((c_-.005-a)/(d_-b+.01)-1),100*((c_+.005-a)/(d_-b-.01)-1),'do làm tròn số gốc','Kết quả tìm kiếm nêu +1,02%, ngoài khoảng làm tròn; phạm vi tổng dư nợ có thể lệch.',1)
ghi('c-tyle-noxau-bds-2024',100*(1.092/1.2079-1),'%','Tỷ lệ nợ xấu bất động sản cuối 2024 so cuối 2023: nợ xấu +9,2% chia dư nợ +20,79%, cùng một nguồn (n09).','2023-2024',2,note='Đổi tương đối của tỷ lệ, không phải điểm phần trăm.',nd=1)
n=w[(w.nuoc=='VNM')].set_index('nam').no_xau.dropna()
for y in (2008,2010,2012,2014,2021,2022,2023,2024): ghi(f'c-noxau-{y}',n[y],'% tổng dư nợ','World Bank FB.AST.NPER.ZS, Việt Nam.',str(y),1,nd=2)
x=w[(w.nuoc=='VNM')].set_index('nam').tin_dung_gdp.dropna()
for a,b in ((2006,2010),): ghi(f'c-tindung-{a}-{b}',x[b]-x[a],'điểm % GDP','World Bank FS.AST.PRVT.GD.ZS, Việt Nam.',f'{a}-{b}',2,nd=1)
json.dump({'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':so},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for s in so: print(s['id'],s['gia_tri'],s['khong_chac']['thap'],s['khong_chac']['cao'],s['n'])
print(T.to_string())
