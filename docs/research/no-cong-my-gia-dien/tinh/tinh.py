"""Tính mọi số của thẻ 34, 35; ghi ket-qua.json."""
import csv,json,hashlib
from pathlib import Path
from datetime import date
import numpy as np
B=Path(__file__).resolve().parent.parent; D=B/'du-lieu'; R=[]
rd=lambda t:list(csv.DictReader(open(D/t)))
def so(id,v,dv,cach,ky,n,kc=None,gc=None,lam=3):
    r=dict(id=id,gia_tri=round(float(v),lam),don_vi=dv,cach=cach,ky=ky,n=n,khong_chac=kc,dung_ket_noi=False)
    if gc: r['ghi_chu']=gc
    R.append(r)
rng=np.random.default_rng(34)
# 34A
L=rd('lai_my_ngay.csv'); ng=[x['ngay'] for x in L]; y2=np.array([float(x['my_2y']) for x in L]); y10=np.array([float(x['my_10y']) for x in L]); ix={d:i for i,d in enumerate(ng)}
H=[x['ngay'] for x in rd('ngay_hop_fed.csv') if x['ngay'] in ix and ix[x['ngay']]>=3]
E=np.array([(int(d[:4]),y2[ix[d]]-y2[ix[d]-1],y10[ix[d]]-y10[ix[d]-1],y10[ix[d]-2]-y10[ix[d]-3]) for d in H])
def hq(M,c=2):
    f=lambda m:np.polyfit(m[:,1],m[:,c],1)[0]
    b=[f(M[rng.integers(0,len(M),len(M))]) for _ in range(10000)]
    return f(M),dict(thap=round(float(np.percentile(b,2.5)),3),cao=round(float(np.percentile(b,97.5)),3),kieu='95%, rút lại ngẫu nhiên các cuộc họp 10.000 lần')
dv='điểm lãi 10 năm / 1 điểm lãi 2 năm, trong ngày họp Fed'
for id,m,k in [('34A_chinh',E,'mọi cuộc họp'),('34A_bo_2009_2015',E[(E[:,0]<2009)|(E[:,0]>2015)],'bỏ 2009–2015'),('34A_tu_2022',E[E[:,0]>=2022],'từ 2022'),('34A_bo_5_ngay_manh',E[np.argsort(-abs(E[:,1]))[5:]],'bỏ 5 ngày lãi 2 năm đổi mạnh nhất')]:
    v,kc=hq(m); so(id,v,dv,'hồi quy, '+k,f'{int(m[:,0].min())}–{int(m[:,0].max())}',len(m),kc)
v,kc=hq(E,3); so('34A_gia',v,'điểm lãi 10 năm hai ngày trước họp / 1 điểm lãi 2 năm ngày họp','phép thử giả, phải ra 0','2006–2026',len(E),kc)
so('34A_so_cuoc_hop',len(E),'cuộc họp','đếm','2006–2026',len(E),lam=0)
# 34B
k=0;t=0
for d in H:
    if d>='2026-06':
        a=y2[ix[d]]-y2[ix[d]-1];b=y10[ix[d]]-y10[ix[d]-1]
        so(f'34B_{d}_2n',a,'điểm','cuối ngày họp trừ cuối ngày trước, lãi 2 năm',d,1);so(f'34B_{d}_10n',b,'điểm','như trên, lãi 10 năm',d,1)
        if abs(a)>=.0299: t+=1;k+=a*b>0
so('34B_dem_du_lon',t,'cuộc họp','lãi 2 năm đổi từ 0,03 điểm','6–12/2026',t,lam=0);so('34B_dem_cung_chieu',k,'cuộc họp','trong số đó, lãi 10 năm cùng chiều','6–12/2026',t,lam=0)
# KW
K=rd('kim_wright.csv');kn=[x['ngay'] for x in K];kf=[float(x['lai_10_nam']) for x in K];kp=[float(x['phan_bu_ky_han']) for x in K];kx={d:i for i,d in enumerate(kn)}
def truoc(d): return max(i for i,x in enumerate(kn) if x<d)
M=len(kn)-1
for r in rd('fed_doi_lai.csv'):
    i=truoc(r['ngay_tang_dau']);j=kx[r['ngay_tang_cuoi']] if r['ngay_tang_cuoi'] else M
    e=r['dot'];so(f'34C_{e}',kf[j]-kf[i],'điểm lãi 10 năm (Kim–Wright)','cuối ngày trước lần tăng đầu tới cuối ngày lần tăng cuối',f'{kn[i]} tới {kn[j]}',1)
    so(f'34C_{e}_6thang_truoc',kf[i]-kf[i-125],'điểm lãi 10 năm (Kim–Wright)','125 ngày giao dịch trước lần tăng đầu',f'{kn[i-125]} tới {kn[i]}',1)
for e,a,b in [('2023','2023-07-26','2023-10-19'),('ca_nam_2026','2025-12-31','2026-12-18'),('2026_len','2026-02-27','2026-10-05'),('2026_xuong','2026-10-05','2026-12-18'),('4_2025','2025-04-03','2025-04-11')]:
    i,j=kx[a],kx[b];d=kf[j]-kf[i];p=kp[j]-kp[i];c='Kim–Wright, hiệu hai ngày'
    so(f'34D_{e}_tong',d,'điểm lãi 10 năm',c,f'{a} tới {b}',2);so(f'34D_{e}_bu',p,'điểm, phần bù kỳ hạn',c,f'{a} tới {b}',2);so(f'34D_{e}_ky_vong',d-p,'điểm, phần kỳ vọng lãi ngắn hạn',c,f'{a} tới {b}',2);so(f'34D_{e}_ty_bu',100*p/d,'% của mức đổi là phần bù','chia',f'{a} tới {b}',2,lam=0)
so('34D_bu_moi_nhat',kp[M],'điểm, phần bù kỳ hạn 10 năm','Kim–Wright',kn[M],1,lam=2);so('34D_ky_vong_moi_nhat',kf[M]-kp[M],'điểm, lãi ngắn hạn bình quân dự kiến 10 năm','Kim–Wright',kn[M],1,lam=2)
# 34E
for r in rd('uoc_luong_no.csv'): so('34E_'+r['ma'],r['diem_co_ban_moi_1_diem_no_gdp'],'điểm cơ bản / +1 điểm % nợ/GDP','số đã công bố: '+r['cach'],r['nguon'],1,gc=r['dai_luong'],lam=2)
nn={int(r['nam']):float(r['no_tren_gdp_pct']) for r in rd('no_cong_my.csv')}
for y in (2001,2007,2020,2024):
    so(f'34E_no_{y}',nn[y],'% GDP, nợ gộp mọi cấp chính quyền','IMF WEO 4/2025',str(y),1,lam=1);so(f'34E_lai_{y}',np.mean([a for a,d in zip(kf,kn) if d[:4]==str(y)]),'%, lãi 10 năm bình quân năm','Kim–Wright',str(y),250,lam=2)
so('34E_vi_du_10_thap',10*1.5/100,'điểm % lãi 10 năm khi nợ/GDP thêm 10 điểm','nhân số thấp nhất','',1,lam=2);so('34E_vi_du_10_cao',10*4/100,'điểm % lãi 10 năm khi nợ/GDP thêm 10 điểm','nhân số cao nhất','',1,lam=2)
i=ix['2026-09-15'];so('34F_10n_tu_15_9',y10[-1]-y10[i],'điểm lãi 10 năm (H.15)','hiệu hai ngày',f'2026-09-15 tới {ng[-1]}',2,lam=2);so('34F_2n_tu_15_9',y2[-1]-y2[i],'điểm lãi 2 năm (H.15)','hiệu hai ngày',f'2026-09-15 tới {ng[-1]}',2,lam=2);so('34F_fed_tu_15_9',.5,'điểm lãi suất Fed','cộng hai lần 0,25','16/9 và 9/12/2026',2,lam=2);so('34F_10n_moi_nhat',y10[-1],'% lãi 10 năm','H.15',ng[-1],1,lam=2)
# 35A
G=rd('gia_dien.csv');gp=[(date.fromisoformat(x['tu_ngay']),float(x['binh_quan_dong_kwh_chua_thue'])) for x in G]
for (a,p),(b,q) in zip(gp,gp[1:]):
    so(f'35A_{b}_pct',100*(q/p-1),'% đổi giá bình quân','chia với mức trước',str(b),2,lam=2,gc='so với giá thực hiện 2010' if p==1077 else None);
    if p!=1077: so(f'35A_{b}_thang',(b-a).days/30.44,'tháng từ lần đổi trước','phép trừ',str(b),2,lam=1)
so('35A_so_lan_tang',sum(q>p for (_,p),(_,q) in zip(gp,gp[1:])),'lần tăng','đếm','3/2011–11/2026',13,lam=0);so('35A_so_lan_giam',sum(q<p for (_,p),(_,q) in zip(gp,gp[1:])),'lần giảm','đếm','3/2011–11/2026',13,lam=0)
so('35A_tong_2011_2026',100*(gp[-1][1]/gp[1][1]-1),'%','chia','3/2011–11/2026',2,lam=0)
# 35B
T={int(x['nam']):(float(x['gia_thanh']),float(x['gia_ban_thuc_hien'])) for x in rd('gia_thanh.csv')}
gia=lambda d:[p for a,p in gp if a<=d][-1]
ok=0;tt=0
for y in T:
    c,p=T[y];so(f'35B_{y}_chenh',p-c,'đồng/kWh, giá bán trừ giá thành','phép trừ',str(y),2,lam=2)
    if y>2018:
        dc=100*(c/T[y-1][0]-1);sau=100*(gia(date(y+2,12,31))/gia(date(y,12,31))-1);so(f'35B_{y}_gia_thanh_pct',dc,'% giá thành so năm trước','chia',str(y),2,lam=2);so(f'35B_{y}_gia_24_thang_sau',sau,'% giá niêm yết đổi trong 24 tháng sau cuối năm','chia',f'{y}–{y+2}',2,lam=2)
        so(f'35B_{y}_gia_trong_nam',100*(gia(date(y,12,31))/gia(date(y-1,12,31))-1),'% giá niêm yết đổi trong năm','chia',str(y),2,lam=2)
        if dc>=2: tt+=1;ok+=sau>0
so('35B_dem_tang',tt,'năm giá thành tăng từ 2%','đếm','2019–2023',5,lam=0);so('35B_dem_gia_theo',ok,'năm trong số đó giá niêm yết tăng trong 24 tháng sau','đếm','2019–2023',5,lam=0)
so('35B_gia_thanh_2018_2023',100*(T[2023][0]/T[2018][0]-1),'%','chia','2018–2023',2,lam=1);so('35B_gia_ban_2018_2023',100*(T[2023][1]/T[2018][1]-1),'%','chia','2018–2023',2,lam=1)
# 35C
for x in rd('cpi_dien.csv'):
    e=float(x['gop_cpi_diem'])/float(x['dien_sinh_hoat_pct']);n=x['ky'].replace(' ','_').replace('tháng','thang').replace('cả_năm','ca_nam')
    so('35C_'+n,10*e,'điểm % CPI / +10% giá điện sinh hoạt','phần góp chia % tăng',x['ky'],1,lam=2);so('35C_giam2_'+n,-2*e,'điểm % CPI khi điện giảm 2%','nhân',x['ky'],1,lam=2)
# 35D
Q=rd('bieu_gia.csv');bac=lambda b:[(float(x['toi_kwh'] or 9e9),float(x['dong_kwh'])) for x in Q if x['bieu']==b and x['nhom']=='sinh hoạt']
def tien(b,k):
    s=0;d=0
    for t,g in bac(b): s+=max(0,min(k,t)-d)*g;d=t
    return s
for k in (100,200,350,500,800):
    a,b=tien('cu',k),tien('moi',k);so(f'35D_ho_{k}_cu',a,'đồng, chưa thuế','cộng theo bậc',f'{k} kWh/tháng',1,lam=0);so(f'35D_ho_{k}_moi',b,'đồng, chưa thuế','cộng theo bậc',f'{k} kWh/tháng',1,lam=0);so(f'35D_ho_{k}_doi',b-a,'đồng','phép trừ',f'{k} kWh/tháng',1,lam=0);so(f'35D_ho_{k}_pct',100*(b/a-1),'%','chia',f'{k} kWh/tháng',1,lam=1)
k=next(k for k in range(701,5000) if tien('moi',k)>=tien('cu',k)); so('35D_ho_hoa_von',k,'kWh/tháng, từ mức này biểu mới đắt hơn','dò từng kWh','biểu mới so biểu cũ',1,lam=0,gc='thêm sau, xem phuong-phap-ghi-them.md')
for id,a,b in [('quan',3152,3089),('mam_non',2072,2030),('quan_cao_diem',5422,5313)]: so(f'35D_{id}_pct',100*(b/a-1),'%','chia','biểu mới so biểu cũ',1,lam=1);so(f'35D_{id}_1000kwh',1000*(b-a),'đồng/1.000 kWh, chưa thuế','nhân','biểu mới so biểu cũ',1,lam=0)
so('35D_quan_cao_so_thuong',5313/3089,'lần, giá cao điểm so giờ bình thường','chia','biểu mới',1,lam=2);so('35D_quan_so_mam_non',3089/2030,'lần, giá quán so giá trường mầm non','chia','biểu mới',1,lam=2)
so('35E_thue',100*(1.10/1.08-1),'%','1,10/1,08','từ 1/1/2027',1,lam=2);so('35E_gop',100*(.98*1.10/1.08-1),'%, tiền trả so với trước 1/11/2026','0,98 × 1,10/1,08','từ 1/1/2027',1,lam=2)
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(),so=R),open(B/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for r in R: print(r['id'],r['gia_tri'],r['khong_chac'] and (r['khong_chac']['thap'],r['khong_chac']['cao']) or '',r['ky'])
