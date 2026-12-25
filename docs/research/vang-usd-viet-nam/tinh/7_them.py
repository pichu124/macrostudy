"""Các phép nghĩ ra SAU khi thấy kết quả (mã T_). Chạy 6_tinh rồi nối thêm vào ket-qua.json. Không dùng để nâng bậc."""
import io,contextlib
from pathlib import Path
src=(Path(__file__).parent/'6_tinh.py').read_text()
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,str(Path(__file__).parent/'6_tinh.py'),'exec'))
n0=len(S); q=37.5/31.1035
# giá trong ngày, chép từ báo
ghi('T_lo_ngay_24_12',134.5-130.5,'triệu đồng/lượng','giá tiệm bán trừ giá tiệm mua lại, vàng miếng SJC','2026-12-24',1)
ghi('T_hoa_von_24_12',(134.5/130.5-1)*100,'%','giá phải tăng bao nhiêu để người mua huề vốn','2026-12-24',1)
NB=26230; w=3613*q*NB/1e6
ghi('T_quy_doi_24_12',w,'triệu đồng/lượng','3613 × 37,5/31,1035 × 26.230 (giá Vietcombank bán)','2026-12-24',1)
ghi('T_chenh_24_12_trieu',134.5-w,'triệu đồng/lượng','134,5 trừ giá quy đổi','2026-12-24',1); ghi('T_chenh_24_12_pct',(134.5/w-1)*100,'%','như trên','2026-12-24',1)
ghi('T_hoa_von_the_gioi_24_12',(1-w*1/130.5)*100,'%','phần giá tiệm mua lại nằm trên giá thế giới quy đổi, sẽ mất nếu phần chênh về 0','2026-12-24',1)
ghi('T_U_22_12_vcb',(26300/26234-1)*100,'%','USD tự do bán 26.300 so Vietcombank bán 26.234','2026-12-22',1); ghi('T_U_22_12_acb',(26300/26320-1)*100,'%','so ACB bán 26.320','2026-12-22',1)
# vàng miếng trừ nhẫn
g=P-Pn
for t,a,b in(('truoc_6_2024','2022-01','2024-05'),('sau_6_2024','2024-07','2026-12')):
    x=g[tu(a,b)]; x=x[~np.isnan(x)]; ghi('T_mieng_tru_nhan_'+t,np.median(x),'điểm %','trung vị phần chênh vàng miếng trừ phần chênh nhẫn',a+'..'+b,len(x))
# tách tháng 8 → 12/2026
a,b=i0['2026-08'],i0['2026-12']; qd=W*q*NH/1e6; tn=qd*(1+P/100)
ghi('T_8_12_the_gioi',(W[b]/W[a]-1)*100,'%','giá thế giới tính bằng USD','2026-08..2026-12',2); ghi('T_8_12_trong_nuoc',(tn[b]/tn[a]-1)*100,'%','giá SJC (quy đổi × (1+P))','2026-08..2026-12',2)
a=i0['2026-07'];b=i0['2026-08']; ghi('T_7_8_the_gioi',(W[b]/W[a]-1)*100,'%','giá thế giới','2026-07..2026-08',2); ghi('T_7_8_trong_nuoc',(tn[b]/tn[a]-1)*100,'%','giá SJC','2026-07..2026-08',2)
# Q2 thêm
for t,gg in(('2012_2019',g1),('2020_5_2024',g2),('6_2024_2026',g3)): kq('T_2A_ngay_'+t,'điểm % phần chênh / +1% giá thế giới','riêng tháng này, theo giai đoạn',dP,[dw,lag(dw,1)],[1,0],gg)
import csv as _c
gm={r['Date'][:7]:float(r['Price']) for r in _c.DictReader(open(G/'tai/gold_monthly.csv'))}
wi=np.array([gm.get(k,np.nan) for k in ky]); dwi=d(100*np.log(wi))
kq('T_2_gia_doc_lap','điểm % phần chênh / +1% giá thế giới','thay giá thế giới trong báo bằng bình quân tháng từ nguồn khác',dP,[dwi,lag(dwi,1)],[1,1])
kq('T_2_gia_doc_lap_ngay','điểm % phần chênh / +1% giá thế giới','như trên, riêng tháng này',dP,[dwi,lag(dwi,1)],[1,0])
kq('T_2_gia_doc_lap_6_2024','điểm % phần chênh / +1% giá thế giới','như trên, từ 6/2024',dP,[dwi,lag(dwi,1)],[1,1],g3)
# Q3: bỏ từng năm
dv='điểm % phần chênh USD / +1 điểm % phần chênh vàng'; v={}
for y in range(2018,2027):
    b_,V,nn,kk,_=ols(dU,[dP,lag(dP,1)],np.array([k[:4]!=str(y) for k in ky])); s_=sqrt(V[1,1]+V[2,2]+2*V[1,2]); v[y]=(b_[1]+b_[2],b_[1]+b_[2]-1.96*s_)
lo=min(v,key=lambda y:v[y][0]); hi_=max(v,key=lambda y:v[y][0])
ghi('T_3A_bo_nam_thap',v[lo][0],dv,f'cách chính bỏ lần lượt từng năm, số thấp nhất (bỏ {lo})','2018..2026',9,ghi_chu=f'đầu dưới khoảng 95% nhỏ nhất: {min(x[1] for x in v.values()):.3f}'); ghi('T_3A_bo_nam_cao',v[hi_][0],dv,f'như trên, số cao nhất (bỏ {hi_})','2018..2026',9)
kq('T_3A_tu_6_2024_bo_10_12_2025',dv,'từ 6/2024, bỏ 10/2025–1/2026',dU,[dP,lag(dP,1)],[1,1],g3&~tu('2025-10','2026-01'))
g18=tu('2018-01','2026-12'); kq('T_3A_co_gia_nh',dv,'cách chính, thêm % đổi giá ngân hàng cùng tháng',dU,[dP,lag(dP,1),d(lnh)],[1,1,0])
m=g18&~np.isnan(U)&~np.isnan(P); c=m&(P>=10)
ghi('T_so_thang_vang_10',c.sum(),'tháng','số tháng phần chênh vàng từ 10%','2018..2026',m.sum()); ghi('T_trong_do_U_duoi_1',(c&(U<1)).sum(),'tháng','trong đó USD tự do cao hơn ngân hàng dưới 1%','2018..2026',c.sum())
ghi('T_U_khi_vang_cao',np.mean(U[c]),'%','bình quân U khi phần chênh vàng từ 10%','2018..2026',c.sum()); ghi('T_U_khi_vang_thap',np.mean(U[m&(P<10)]),'%','bình quân U khi phần chênh vàng dưới 10%','2018..2026',(m&(P<10)).sum())
i=i0['2026-08'];j=i0['2026-12']; ghi('T_U_8_12_2026',U[j]-U[i],'điểm %','U tháng 12 trừ tháng 8/2026','2026-08..2026-12',2); ghi('T_P_8_12_2026',P[j]-P[i],'điểm %','P tháng 12 trừ tháng 8/2026','2026-08..2026-12',2)
D12=D[i0['2026-12']]; ghi('T_cach_tran_12_2026',D12,'%','giá ngân hàng bán thấp hơn giá trần','2026-12',1); ghi('T_cach_tran_11_2025',D[i0['2025-11']],'%','như trên','2025-11',1)
ghi('T_U_cao_nhat',np.nanmax(U[g18]),'%','tháng cao nhất từ 2018: '+ky[int(np.nanargmax(np.where(g18,U,np.nan)))],'2018..2026',m.sum())
# đếm tháng từ 7/2026
r6=[k for k in ky if k>='2026-07']; c1=sum(dP[i0[k]]*dw[i0[k]]<0 for k in r6); c2=sum(dU[i0[k]]*dP[i0[k]]>0 for k in r6)
ghi('T_Q2_so_thang_nguoc_2026',c1,'tháng','trong 6 tháng 7–12/2026, số tháng phần chênh vàng đi ngược giá thế giới','2026-07..2026-12',6)
ghi('T_Q3_so_thang_cung_2026',c2,'tháng','trong 6 tháng 7–12/2026, số tháng phần chênh USD đi cùng phần chênh vàng','2026-07..2026-12',6,ghi_chu='nhiều tháng chỉ có 1–2 bài báo ghi giá USD tự do')
ghi('T_cach_tran_06_2026',D[i0['2026-06']],'%','giá ngân hàng bán thấp hơn giá trần','2026-06',1); ghi('T_U_06_2026',U[i0['2026-06']],'%','trung vị tháng','2026-06',2); ghi('T_P_07_2026',P[i0['2026-07']],'%','trung vị tháng','2026-07',5)
ghi('T_U_ba_thang_sau_6_2024',np.mean(U[i0['2024-07']:i0['2024-10']]),'%','bình quân U 7–9/2024','2024-07..2024-09',3)
ghi('T_P_2023_thap',np.nanmin(P[tu('2023-01','2023-12')]),'%','P thấp nhất trong các tháng 2023','2023',12); ghi('T_U_2023_tb',np.nanmean(U[tu('2023-01','2023-09')]),'%','bình quân U 1–9/2023','2023-01..2023-09',9)
ghi('T_vi_du_USD_1000',1000*(28080-26358)/1e6,'triệu đồng','chênh cho 1.000 USD ngày 8/11/2025','2025-11-08',1); ghi('T_U_8_11_2025',(28080/26358-1)*100,'%','28.080 so 26.358','2025-11-08',1)
ghi('T_P_12_2025',P[i0['2025-12']],'%','trung vị tháng','2025-12',4); ghi('T_Pt_12_2025',Pt[i0['2025-12']],'triệu đồng/lượng','trung vị tháng','2025-12',4)
ghi('T_neu_hep_nhu_thang_8',134.5-w*(1+P[i0['2026-08']]/100),'triệu đồng/lượng','giá thế giới và tỷ giá đứng yên ngày 24/12, phần chênh về mức tháng 8/2026: giá tiệm bán giảm bấy nhiêu','2026-12-24',1)
ghi('T_P_03_2024',P[i0['2024-03']],'%','trung vị tháng','2024-03',4)
# thêm sau khi có người soát: nhóm so sánh cho T_trong_do_U_duoi_1
_k18=tu('2018-01','2026-12'); _v=[(P[j],U[j]) for j in np.arange(len(P))[_k18] if P[j]==P[j] and U[j]==U[j]]; _c=[u for p,u in _v if p>=10]; _t=[u for p,u in _v if p<10]
ghi('S_vang_cao_U_tu_1',sum(u>=1 for u in _c),'tháng','vàng chênh từ 10% mà USD tự do chênh từ 1%','2018..2026',len(_c)); ghi('S_vang_thap_U_tu_1',sum(u>=1 for u in _t),'tháng','vàng chênh dưới 10% mà USD tự do chênh từ 1%','2018..2026',len(_t))
import csv as _k
F={r['ngay']:r for r in _k.DictReader(open(G/'du-lieu/CHI_TREN_MAY_TAM_finhay.csv'))}['2026-12-25']
S.append(dict(id='F_ban_25_12',gia_tri=float(F['ban']),don_vi='triệu đồng/lượng',cach='giá tiệm SJC bán vàng miếng, lấy qua Finhay',ky='2026-12-25',n=1,khong_chac=None,dung_ket_noi=True)); S.append(dict(id='F_mua_25_12',gia_tri=float(F['mua']),don_vi='triệu đồng/lượng',cach='giá tiệm SJC mua lại vàng miếng, lấy qua Finhay',ky='2026-12-25',n=1,khong_chac=None,dung_ket_noi=True))
json.dump({'phuong_phap_sha256':hashlib.sha256((G/'phuong-phap.md').read_bytes()).hexdigest(),'so':S},open(G/'ket-qua.json','w'),ensure_ascii=False,indent=1)
for s in S[n0:]: print(s['id'],s['gia_tri'],s['ky'],s['n'],s['cach'][-45:],s['khong_chac'] and (s['khong_chac']['thap'],s['khong_chac']['cao']),s.get('ghi_chu',''))
