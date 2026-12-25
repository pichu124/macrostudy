# X_: nghĩ ra SAU khi xem số. L_: chép từ bài nghiên cứu, sai số = ±1,96 × sai số chuẩn của bài.
x0=cat(dl(C['chung']),'2010Q1','2026Q3',COV); yy=lag(y,(0,1,2,3),'y')
z=x0.copy(); z[(z.index>=q('2012Q4'))&(z.index<=q('2013Q4'))]=np.nan; e=nw(z,yy,list(yy.columns)); ghi('X_A2_bo_2012Q4_2013',e[0],dv,'như A2, bỏ quãng thu nhập nhảy vì đổi thuế cuối 2012','2010Q1..2026Q3',e[3],e[1],e[2],C95,'thêm sau')
z=x0.copy(); z[z.index<q('2022Q1')]=np.nan; e=nw(z,yy,list(yy.columns)); ghi('X_A2_tu_2022',e[0],dv,'như A2, chỉ từ 2022','2022Q1..2026Q3',e[3],e[1],e[2],C95,'thêm sau, rất ít quan sát')
z=cat(dl(C['chung']),'1985Q1','2009Q4'); e=nw(z,yy,list(yy.columns)); ghi('X_A1_1985_2009',e[0],dv,'như A1, tới 2009','1985Q1..2009Q4',e[3],e[1],e[2],C95,'thêm sau')
z=cat(dl(C['chung']),'2010Q1','2019Q4'); e=nw(z,yy,list(yy.columns)); ghi('X_A1_2010_2019',e[0],dv,'như A1, 2010-2019','2010Q1..2019Q4',e[3],e[1],e[2],C95,'thêm sau')
for k in ('gia','luong'):
    f=lambda m:toc(P(m+('G' if k=='gia' else 'X')),T2,Tc)-toc(P(m+('G' if k=='gia' else 'X')),M('2015-01'),M('2020-01'))
    u=[f(m) for m in nhap]; w_=[f(m) for m in it]; se=np.sqrt(np.var(u,ddof=1)/4+np.var(w_,ddof=1)/6); e=np.mean(u)-np.mean(w_); ghi('X_B1_nen_2015_2019_'+k,e,'điểm % mỗi năm','như B1, lấy nền 2015-2019','2025-01..2026-10 so 2015-01..2020-01',10,e-2.31*se,e+2.31*se,'95%, t 8 bậc, chỉ 10 nhóm','thêm sau')
ghi('X_tieu_dung_8_den_10',g(s('DPCERX-M'),M('2026-08'),M('2026-10')),'%','tiêu dùng thật, so thẳng','2026-08..2026-10',note='thêm sau')
ghi('X_tiet_kiem_thang_1',s('A072RC-M')['2026-01'],'% thu nhập khả dụng','tỷ lệ tiết kiệm','2026-01',note='thêm sau')
ghi('X_10_nam_thang_10',s('RIFLGFCY10_N.M')['2026-10'],'%','lợi suất 10 năm','2026-10',note='thêm sau')
ghi('X_noi_that_2023',g(C['noi_that'].groupby(C['noi_that'].index.year).mean(),2022,2023),'%','nội thất Mỹ, cả năm','2023',note='thêm sau')
ghi('X_quan_ao_2023',g(C['quan_ao'].groupby(C['quan_ao'].index.year).mean(),2022,2023),'%','quần áo giày dép Mỹ, cả năm','2023',note='thêm sau')
a=C['noi_that']; ghi('X_noi_that_9t_2026',g(pd.Series({0:a['2025Q1':'2025Q3'].mean(),1:a['2026Q1':'2026Q3'].mean()}),0,1),'%','nội thất Mỹ, ba quý đầu 2026 so cùng kỳ','2026Q1..2026Q3',3,note='thêm sau')
for i,b_,se_,t in (('luong_mua',-0.57,0.11,'lượng mua'),('chi_tieu',-0.63,0.13,'chi tiêu thật'),('gia',0.20,0.07,'giá')):
    for h_,k_ in ((None,''),(-1,'_thap'),(1,'_cao')): ghi(f'L_thue_{i}{k_}',b_+(h_ or 0)*1.96*se_,'% / +1 điểm mức chịu thuế (thuế × tỷ trọng hàng nhập)',f'{t}; chép từ FEDS 2026-035r1, bảng 3','2024-01..2025-12',108626,b_-1.96*se_,b_+1.96*se_,C95,'số của bài nghiên cứu, không tự tính')
for i in ('N1_chinh','A1_chinh'):
    r=[k for k in R if k['id']==i][0]
    for h_ in ('thap','cao'): ghi(f'{i}_95_{h_}',r['khong_chac'][h_],r['don_vi'],'đầu khoảng 95% của '+i,r['ky'],r['n'])
