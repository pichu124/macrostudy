"""Tính theo phuong-phap.md, ghi ket-qua.json. Mỗi phép NW trễ 3, khoảng 95%."""
import csv,json,hashlib,sys
import numpy as np
from math import erfc,sqrt
from pathlib import Path
G=Path(__file__).resolve().parent.parent
R=list(csv.DictReader(open(G/'du-lieu/thang.csv')))
ky=[r['ky'] for r in R]; i0={k:i for i,k in enumerate(ky)}
assert len(ky)==(int(ky[-1][:4])-int(ky[0][:4]))*12+int(ky[-1][5:])-int(ky[0][5:])+1
A={c:np.array([float(r[c]) if r[c] else np.nan for r in R]) for c in('P_pct','P_trieu','Pn_pct','the_gioi_usd','U_pct','ngan_hang','trung_tam')}
P,Pt,Pn,W,U,NH,TT=A.values(); n=len(ky)
S=[]
def ghi(id,v,dv,cach,ky_,nn,kc=None,**k): S.append(dict(id=id,gia_tri=round(float(v),3),don_vi=dv,cach=cach,ky=ky_,n=int(nn),khong_chac=kc,dung_ket_noi=False,**k))
def lag(x,k):
    y=np.full(n,np.nan)
    if k>=0: y[k:]=x[:n-k]
    else: y[:k]=x[-k:]
    return y
d=lambda x,k=1:x-lag(x,k)
def ols(y,X,mask=None,L=3):
    X=np.column_stack([np.ones(n)]+X); ok=~np.isnan(y)&~np.isnan(X).any(1)
    if mask is not None: ok&=mask
    t=np.where(ok)[0]; x=X[ok]; yy=y[ok]; XX=np.linalg.inv(x.T@x); b=XX@x.T@yy; e=yy-x@b; u=x*e[:,None]; M=u.T@u
    for l in range(1,L+1):
        w=1-l/(L+1)
        for a in range(len(t)):
            j=np.searchsorted(t,t[a]-l)
            if j<len(t) and t[j]==t[a]-l: m=np.outer(u[a],u[j]); M+=w*(m+m.T)
    V=XX@M@XX*len(yy)/(len(yy)-x.shape[1]); return b,V,len(yy),ky[t[0]]+'..'+ky[t[-1]],1-(e@e)/((yy-yy.mean())@(yy-yy.mean()))
def kq(id,dv,cach,y,X,w,mask=None,L=3,**k):
    b,V,nn,kk,r2=ols(y,X,mask,L); w=np.r_[0,w]; v=w@b; s=sqrt(w@V@w); p=erfc(abs(v/s)/sqrt(2))
    ghi(id,v,dv,cach,kk,nn,dict(thap=round(v-1.96*s,3),cao=round(v+1.96*s,3),kieu='95% Newey-West'),p=round(p,4),r2=round(r2,3),**k); return v
def tu(a,b): return np.array([a<=k<=b for k in ky])
# ---- mức từng thời kỳ
for m in ('2012-03','2013-06','2016-06','2019-06','2022-10','2024-02','2024-05','2024-07','2025-02','2025-05','2025-11','2026-02','2026-08','2026-10','2026-11','2026-12'):
    i=i0[m]; ghi('P_'+m,P[i],'%','trung vị tháng, giá bán SJC so giá thế giới quy đổi',m,int(R[i]['n_vang'])); ghi('Pt_'+m,Pt[i],'triệu đồng/lượng','như trên',m,int(R[i]['n_vang']))
    if not np.isnan(Pn[i]): ghi('Pn_'+m,Pn[i],'%','nhẫn trơn so giá thế giới quy đổi',m,int(R[i]['n_vang']))
for m in ('2019-06','2021-02','2022-07','2023-05','2024-03','2024-05','2024-08','2025-09','2025-11','2025-12','2026-03','2026-08','2026-10','2026-11','2026-12'):
    i=i0[m]; ghi('U_'+m,U[i],'%','trung vị tháng, USD tự do bán so ngân hàng bán',m,int(R[i]['n_usd']))
# ---- Q1
E=[('nd24_2012','2012-05','rong'),('dau_thau_2013','2013-03','hep'),('ngung_thau_2013','2013-12','rong'),('dau_thau_2024','2024-04','hep'),('ban_thang_2024','2024-06','hep'),('nd232_2025','2025-10','khong')]
def cs(x,i,w): 
    a,b=x[max(0,i-w):i],x[i+1:i+1+w]
    return np.nanmean(b)-np.nanmean(a) if (~np.isnan(a)).any() and (~np.isnan(b)).any() else np.nan
for w in(3,6):
    gia=np.array([cs(P,i,w) for i in range(w,n-w)]); 
    for t,m,h in E:
        i=i0[m]; v=cs(P,i,w); p=float(np.mean(np.abs(gia)>=abs(v)))
        ghi(f'Q1_{t}_{w}t',v,'điểm %',f'bình quân P {w} tháng sau trừ {w} tháng trước, bỏ tháng xảy ra',m,2*w,dict(thap=round(float(np.quantile(gia,.05)),2),cao=round(float(np.quantile(gia,.95)),2),kieu='khoảng 5–95% của mọi tháng khác'),cho=h,phan_thang_khac_lon_bang=round(p,3))
        if not np.isnan(cs(Pn,i,w)): ghi(f'Q1_{t}_{w}t_nhan',cs(Pn,i,w),'điểm %','như trên với nhẫn trơn',m,2*w)
        ghi(f'Q1_{t}_{w}t_the_gioi',(np.nanmean(W[i+1:i+1+w])/np.nanmean(W[i-w:i])-1)*100,'%','giá thế giới cùng cửa sổ',m,2*w)
# ---- Q2
lw=100*np.log(W); dw=d(lw); dP=d(P); dPn=d(Pn); al=np.ones(n,bool)
dv='điểm % phần chênh / +1% giá thế giới'
g1,g2,g3=tu('2012-01','2019-12'),tu('2020-01','2024-05'),tu('2024-06','2026-12')
kq('2A_chinh',dv,'ΔP theo %Δ thế giới tháng này + tháng trước, cộng lại',dP,[dw,lag(dw,1)],[1,1])
kq('2A_ngay',dv,'riêng tháng này',dP,[dw,lag(dw,1)],[1,0]); kq('2A_thang_truoc',dv,'riêng tháng trước',dP,[dw,lag(dw,1)],[0,1])
for t,g in(('2012_2019',g1),('2020_5_2024',g2),('6_2024_2026',g3)): kq('2A_'+t,dv,'cách chính, giai đoạn',dP,[dw,lag(dw,1)],[1,1],g)
kq('2B_3thang',dv,'thay đổi ba tháng',d(P,3),[d(lw,3)],[1],None,5)
up,dn=np.where(dw>0,dw,0.),np.where(dw<0,dw,0.); up[np.isnan(dw)]=np.nan
kq('2C_tang',dv,'chỉ tháng thế giới tăng',dP,[up,dn],[1,0]); kq('2C_giam',dv,'chỉ tháng thế giới giảm',dP,[up,dn],[0,1])
kq('2D_nhan',dv,'nhẫn trơn thay cho vàng miếng',dPn,[dw,lag(dw,1)],[1,1])
kq('2_thu_thang_sau',dv,'phép phải ra 0: giá thế giới tháng SAU',dP,[lag(dw,-1),dw,lag(dw,1)],[1,0,0])
# ---- Q3
dU=d(U); dv='điểm % phần chênh USD / +1 điểm % phần chênh vàng'
kq('3A_chinh',dv,'ΔU theo ΔP tháng này + tháng trước, cộng lại',dU,[dP,lag(dP,1)],[1,1])
for t,g in(('2018_2019',tu('2018-01','2019-12')),('2020_5_2024',g2),('6_2024_2026',g3)): kq('3A_'+t,dv,'cách chính, giai đoạn',dU,[dP,lag(dP,1)],[1,1],g)
kq('3B_3thang',dv,'thay đổi ba tháng',d(U,3),[d(P,3)],[1],None,5)
kq('3C_nhan',dv,'nhẫn trơn',dU,[dPn,lag(dPn,1)],[1,1])
kq('3D_bo_10_12_2025',dv,'cách chính, bỏ 10/2025–1/2026',dU,[dP,lag(dP,1)],[1,1],~tu('2025-10','2026-01'))
kq('3_thu_thang_sau',dv,'phép phải ra 0: ΔP tháng SAU',dU,[lag(dP,-1),dP,lag(dP,1)],[1,0,0])
ok=~np.isnan(U)&~np.isnan(P)&tu('2018-01','2026-12'); ghi('3E_tuong_quan_muc',np.corrcoef(U[ok],P[ok])[0,1],'hệ số từ −1 tới 1','hai phần chênh, theo mức, từ 2018',"2018-01..2026-12",ok.sum(),ghi_chu='so mức, dễ trùng hợp')
i=i0['2024-06']
for w in(3,6): ghi(f'3F_U_dot_6_2024_{w}t',cs(U,i,w),'điểm %',f'U {w} tháng sau trừ {w} tháng trước 6/2024','2024-06',2*w)
# ---- Q4
bd=np.array([.03 if k<'2022-10' else .05 for k in ky]); bd[i0['2022-10']]=np.nan
D=(TT*(1+bd)/NH-1)*100; D[~tu('2016-01','2026-12')]=np.nan
ok=~np.isnan(D)&~np.isnan(U); sat=D<.5
for t,g in(('ca_mau',al),('tu_11_2022',tu('2022-11','2026-12'))):
    a,b=U[ok&sat&g],U[ok&~sat&g]; se=sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
    ghi('4A_sat_tran_'+t,a.mean(),'%','bình quân U khi giá ngân hàng cách trần dưới 0,5%',t,len(a)); ghi('4A_xa_tran_'+t,b.mean(),'%','bình quân U khi cách trần từ 0,5%',t,len(b))
    ghi('4A_hieu_'+t,a.mean()-b.mean(),'điểm %','sát trừ xa',t,len(a)+len(b),dict(thap=round(a.mean()-b.mean()-1.96*se,3),cao=round(a.mean()-b.mean()+1.96*se,3),kieu='95%, chưa tính các tháng liền nhau giống nhau'))
    kq('4A_hieu_nw_'+t,'điểm %','sát trừ xa, sai số Newey–West 6 trễ',U,[np.where(np.isnan(D),np.nan,sat*1.)],[1],g,6)
kq('4B_doi_cach_tran','điểm % U / cách trần hẹp lại 1 điểm %','ΔU theo −Δ khoảng cách',dU,[-d(D)],[1])
lnh=100*np.log(NH); kq('4C_doi_gia_3t','điểm % U / giá ngân hàng tăng 1% trong ba tháng','U(3 tháng đổi) theo % đổi giá ngân hàng cùng ba tháng',d(U,3),[d(lnh,3)],[1],None,5)
kq('4D_co_ca_vang_cach_tran','điểm % U / cách trần hẹp lại 1 điểm %','mức U theo −khoảng cách và P',U,[-D,P],[1,0],None,6); kq('4D_co_ca_vang_P','điểm % U / +1 điểm % P','mức U theo −khoảng cách và P',U,[-D,P],[0,1],None,6)
kq('4_thu_thang_sau','điểm % U / cách trần hẹp lại 1 điểm %','phép phải ra 0: đổi khoảng cách tháng SAU',dU,[-lag(d(D),-1),-d(D)],[1,0])
# ---- Q5
f3=lag(lnh,-3)-lnh; g=tu('2018-01','2026-12'); dv='% giá ngân hàng ba tháng tới / +1 điểm % U'
kq('5A_bao_truoc',dv,'đổi ba tháng tới theo U',f3,[U],[1],g,5); kq('5B_bao_truoc_co_qua_khu',dv,'thêm % đổi ba tháng qua',f3,[U,d(lnh,3)],[1,0],g,5)
hi=(U>=2)&g; okf=~np.isnan(f3)&~np.isnan(U)&g
ghi('5C_sau_U_tren_2',np.mean(f3[okf&hi]),'%','bình quân % đổi giá ngân hàng ba tháng sau khi U từ 2% trở lên','2018..2026',(okf&hi).sum()); ghi('5C_sau_U_duoi_2',np.mean(f3[okf&~hi]),'%','như trên, U dưới 2%','2018..2026',(okf&~hi).sum())
ghi('5C_ty_le_tang_tren_2',np.mean(f3[okf&hi]>0)*100,'% số tháng','giá ngân hàng cao hơn sau ba tháng, U từ 2%','2018..2026',(okf&hi).sum()); ghi('5C_ty_le_tang_duoi_2',np.mean(f3[okf&~hi]>0)*100,'% số tháng','như trên, U dưới 2%','2018..2026',(okf&~hi).sum())
json.dump({'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':S},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for s in S: print(s['id'],s['gia_tri'],s['ky'],s['n'],s['khong_chac'] and (s['khong_chac']['thap'],s['khong_chac']['cao']),s.get('p',''),s.get('phan_thang_khac_lon_bang',''))
