# phép cộng, chạy trong uoc_luong.py
def nhan(s): return ((1+s/100).prod()-1)*100
tp=M.thuc_pham; ng='Cục Thống kê, báo cáo giá tháng 11/2026'
ghi('p19_trong_so_an_uong',1.56/4.35*100,'% giỏ CPI','đóng góp 1,56 điểm chia mức tăng 4,35%','bình quân 11 tháng 2026',1,.64/1.8*100,.28/.78*100,'ba cách chia số đã làm tròn')
ghi('p19_trong_so_thuc_pham',.26/1.19*100,'% giỏ CPI','0,26 điểm chia 1,19%','2026-11',1)
ghi('p19_trong_so_luong_thuc',.45/12.19*100,'% giỏ CPI','0,45 điểm chia 12,19%','năm 2024',1)
an=1.56/4.35*100-.26/1.19*100-.45/12.19*100
ghi('p19_trong_so_an_ngoai',an,'% giỏ CPI','ăn uống trừ thực phẩm trừ lương thực','2026',1)
ghi('p19_phan_an_uong_trong_cpi',1.56/4.44*100,'%','1,56 điểm trong 4,44%','bình quân 11 tháng 2026',1)
ghi('p19_dong_gop_an_ngoai',an*7.06/100,'điểm %','trọng số ăn ngoài nhân 7,06%','bình quân 11 tháng 2026',1,ghi_chu='xấp xỉ, vì trọng số suy từ số làm tròn')
ghi('p19_trong_so_thit_lon',.12/2.9*100,'% giỏ CPI','0,12 điểm chia 2,9%','2026-03',1)
x=[r for r in so if r['id']=='p19_bao_cong_don_1'][0]['gia_tri']; ghi('p19_bao_vao_cpi',x*.26/1.19,'điểm %','giá thực phẩm +1,944 điểm nhân trọng số thực phẩm','CPI của riêng tỉnh bị bão',5)
x=[r for r in so if r['id']=='p19_gao_6'][0]['gia_tri']; ghi('p19_gao_vao_cpi',x*.45/12.19,'điểm % cho +10%','lương thực +2,091% nhân trọng số lương thực','toàn kỳ',179)
ghi('p19_heo_2019',nhan(tp['2019-09':'2020-01']),'%','giá thực phẩm cộng dồn 9/2019 tới 1/2020','2019-09..2020-01',5)
ghi('p19_heo_2025_dau',nhan(tp['2025-07':'2025-08']),'%','giá thực phẩm cộng dồn 7-8/2025','2025-07..2025-08',2)
ghi('p19_tp_2026_3_11',nhan(tp['2026-03':'2026-11']),'%','giá thực phẩm cộng dồn 3-11/2026','2026-03..2026-11',9)
# hai đợt bão chưa nhìn trước khi ghi cách đo
for b_ in(0,1):
    ii=[1,3]; v=[hs(TP,mo[i],E[i][2],E[i][3],0,b_) for i in ii]; G=[]
    for i in ii:
        g_=[hs(TP,t,E[i][2],E[i][3],0,b_) for t in TP.index if all(abs((t-m).n)>3 for m in mo) and t+b_<=TP.index[-1]]; g_=np.array([q for q in g_ if q==q]); G.append(rng.choice(g_-g_.mean(),10000))
    R=np.mean(G,axis=0); q=np.quantile(abs(R),.9); m=np.mean(v); ghi(f'p19_bao_mu_{b_}',m,'điểm %',f'chỉ hai đợt chưa nhìn trước (10/2022, 10/2025), tháng 0 tới {b_}; xác suất tình cờ {np.mean(abs(R)>=abs(m)):.3f}','2022, 2025',2,m-q,m+q,'90%, xáo tháng không bão')
# ví dụ quán ăn GIẢ ĐỊNH: doanh thu 120 triệu/tháng, 3 người làm
DT=120.; NL=.38*DT; W=6.6; NC=3*W*1.215; DIEN=4.; VAY=200.
gd='quán GIẢ ĐỊNH: doanh thu 120 triệu/tháng, nguyên liệu 38%, 3 người làm lương 6,6 triệu, vay 200 triệu, tiền điện 4 triệu'
ghi('p18_vd_nhan_cong',NC/DT*100,'% doanh thu','3 người x 6,6 triệu x 1,215; '+gd,'giả định',1)
a1=3*.39*.215/DT*100; a2=NC*(5.7/5.31-1)/DT*100
ghi('p18_vd_luong_thap',a1,'% doanh thu','chỉ nền đóng bảo hiểm tăng 390.000 đồng/người x 21,5%','giả định',1)
ghi('p18_vd_luong_cao',a2,'% doanh thu','cả quỹ lương tăng theo tỷ lệ 5,7/5,31','giả định',1)
ghi('p18_vd_luong_thap_dong',3*390*.215,'nghìn đồng/tháng','như trên','giả định',1); ghi('p18_vd_luong_cao_dong',NC*(5.7/5.31-1)*1000,'nghìn đồng/tháng','như trên','giả định',1)
ghi('p18_vd_lai',VAY*.02/12/DT*100,'% doanh thu','lãi tăng 2 điểm %/năm trên 200 triệu','giả định',1); ghi('p18_vd_lai_dong',VAY*.02/12*1000,'nghìn đồng/tháng','như trên','giả định',1)
ghi('p18_vd_dien',-DIEN*.02/DT*100,'% doanh thu','tiền điện 4 triệu, giá giảm 2%','giả định',1); ghi('p18_vd_dien_dong',-DIEN*.02*1000,'nghìn đồng/tháng','như trên','giả định',1)
ghi('p18_vd_nguyen_lieu',NL*.05/DT*100,'% doanh thu','nguyên liệu đổi 5%','giả định',1); ghi('p18_vd_nguyen_lieu_dong',NL*.05*1000,'nghìn đồng/tháng','như trên','giả định',1)
ghi('p18_vd_ke_toan',1/DT*100,'% doanh thu','thuê kê khai 1 triệu/tháng','giả định',1,1/DT*100,3/DT*100,'phí 1 tới 3 triệu')
ghi('p18_gtgt',(1.10/1.08-1)*100,'%','giá gồm thuế khi thuế từ 8% lên 10%, tính hết vào giá','từ 1/1/2027',1)
