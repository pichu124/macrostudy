"""Tính cho thẻ 30, 31. Chạy: python3 tinh/2_tinh.py"""
import hashlib, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings('ignore')
B = Path(__file__).resolve().parents[1]; K = B.parent; D = B/'du-lieu'; so = []
def ghi(id, v, dv, cach, ky=None, n=None, kc=None, note=None):
    r = dict(id=id, gia_tri=None if v is None else round(float(v), 4), don_vi=dv, cach=cach, ky=ky, n=n, khong_chac=kc, dung_ket_noi=False)
    if note: r['ghi_chu'] = note
    so.append(r); print(f"{id:32s} {r['gia_tri']!s:>10} {dv[:48]:48s} {ky} n={n} {kc and (kc['thap'], kc['cao'])}")
def hq(id, y, X, dv, cach, tong=None, L=4, note=None):
    Z = pd.concat([y.rename('y'), X], axis=1).dropna().sort_index(); m = sm.OLS(Z.y, sm.add_constant(Z.drop(columns='y'))).fit(cov_type='HAC', cov_kwds={'maxlags': L}, use_t=True)
    c = tong or [X.columns[0]]; R = np.zeros(len(m.params)); R[[list(m.params.index).index(i) for i in c]] = 1; t = m.t_test(R); lo, hi = t.conf_int()[0]
    ghi(id, t.effect[0], dv, cach, f'{Z.index[0]}–{Z.index[-1]}', len(Z), dict(thap=round(lo, 3), cao=round(hi, 3), kieu=f'95%, Newey–West {L}'), note); return m, Z
Q = lambda s: pd.PeriodIndex(s, freq='Q')
x = pd.read_csv(D/'xuat_nhap_thang.csv'); x['ky'] = [f'{a}Q{(b-1)//3+1}' for a, b in zip(x.nam, x.thang)]
xq = x.groupby(['chieu', 'hang', 'ky'])[['tan', 'nghin_usd']].sum(min_count=3); V = xq.nghin_usd.unstack([0, 1])/1e6; T = xq.tan.unstack([0, 1])/1e6
z = pd.read_csv(D/'xuat_quy_2019.csv').set_index(['hang', 'ky'])
for h in ('dien_tu', 'dien_thoai', 'det_may', 'giay', 'thep'):
    for k in ('2019Q3', '2019Q4'): V.loc[k, ('xuat', h)] = z.trieu_usd[h, k]/1e3
for k in ('2019Q3', '2019Q4'): T.loc[k, ('xuat', 'thep')] = z.nghin_tan['thep', k]/1e3
V.index = Q(V.index); T.index = Q(T.index); V = V.sort_index(); T = T.sort_index()
def yoy(s): s = s.copy(); s = s[s > 0]; t = s.copy(); t.index = t.index+4; return (100*(np.log(s)-np.log(t.reindex(s.index)))).dropna()
e = yoy(V['xuat', 'dien_tu']+V['xuat', 'dien_thoai']); mt = yoy(V['xuat', 'dien_tu']); dt = yoy(V['xuat', 'dien_thoai']); mac = yoy(V['xuat', 'det_may']+V['xuat', 'giay'])
W = pd.read_csv(D/'the_gioi.csv'); w = lambda c: W[W.chuoi == c].set_index('ky').gia_tri
a, b, g = (w(c) for c in ('410.TO.000.Q', '158.TO.000.Q', '000.TO.000.Q'))
for s in (a, b, g): s.index = Q([i.replace('-', '') for i in s.index])
# quý 1/2026 từ số tháng
for s, c in ((a, '410.TO.000.M'), (b, '158.TO.000.M')): s[pd.Period('2026Q1')] = w(c)[['2026-01', '2026-02', '2026-03']].sum()
kd = yoy(a+b); khac = yoy(g-a-b); han, dai = yoy(a), yoy(b)
M = pd.read_csv(D/'my_dau_tu_may_tinh.csv'); r = M[M.chuoi == 'BEA/NIPA-T50305/B935RC-Q'].set_index('ky').gia_tri; r.index = Q([i.replace('-', '') for i in r.index]); bea = yoy(r)
DV = '% xuất khẩu điện tử + điện thoại / +1%'; F = lambda **k: pd.DataFrame(k)
print('## A')
hq('A1_chinh', e, F(kd=kd), DV, 'y/y theo xuất khẩu Hàn + Đài cùng quý')
hq('A2_tru_the_gioi', e, F(kd=kd, k=khac), DV, 'như A1, trừ xuất khẩu phần còn lại của thế giới')
hq('A3_my_may_tinh', e, F(b=bea), DV, 'theo tiền Mỹ đầu tư vào máy tính (BEA)')
hq('A5_bo_2026', e[:'2025Q4'], F(kd=kd), DV, 'như A1, bỏ 2026')
hq('A6_truoc_2023', e[:'2022Q4'], F(kd=kd), DV, 'như A1, tới 2022'); hq('A6_tu_2023', e['2023Q1':], F(kd=kd), DV, 'như A1, từ 2023', L=2)
hq('A_rieng_dien_tu', mt, F(kd=kd), DV, 'riêng máy tính, linh kiện'); hq('A_rieng_dien_thoai', dt, F(kd=kd), DV, 'riêng điện thoại')
hq('A_rieng_dai_loan', e, F(d=dai), DV, 'theo riêng Đài Loan'); hq('A_rieng_han', e, F(d=han), DV, 'theo riêng Hàn Quốc')
hq('A_thu_det_may_1', mac, F(kd=kd), '% dệt may + giày / +1%', 'phép thử: dệt may, giày, như A1'); hq('A_thu_det_may_2', mac, F(kd=kd, k=khac), '% dệt may + giày / +1%', 'phép thử: dệt may, giày, như A2')
s2 = kd.copy(); s2.index = s2.index-2; hq('A_thu_hai_quy_sau', e, F(s=s2, kd=kd), DV, 'phép thử: Hàn + Đài hai quý sau, trừ quý này')
hq('A3_thu_det_may', mac, F(b=bea), '% dệt may + giày / +1%', 'phép thử: dệt may, giày theo đầu tư máy tính của Mỹ')
n = lambda c: w(c).pipe(lambda s: 100*np.log(s).diff()); tg = n('000.MAMTOTIC.000.A'); vn = n('704.MAMTOF.000.A')
hq('A4_nam_mach_tich_hop', vn['2001':], F(t=tg['2001':]), '% hàng điện tử Việt Nam / +1% mạch tích hợp toàn cầu', 'theo năm, WTO', L=2)
hq('A4_thu_quan_ao', n('704.MACL.000.A')['2001':], F(t=tg['2001':]), '% quần áo Việt Nam / +1%', 'phép thử theo năm: quần áo', L=2)
for c, t in ((('764', 'thai_lan')), ('458', 'malaysia'), ('608', 'philippines')): hq(f'A4_{t}', n(c+'.MAMTOF.000.A')['2001':], F(t=tg['2001':]), '% hàng điện tử nước này / +1%', 'theo năm, nước khác', L=2)
print('## B')
def did(h, tr, sa):
    f = lambda c, p: np.log(w(f'{c}.{h}.000.A')[p[0]:p[1]]).mean(); return 100*((f('704', sa)-f('704', tr))-np.mean([f(c, sa)-f(c, tr) for c in ('764', '458', '608', '360')]))
P = 'điểm log ×100, Việt Nam so với bốn nước'
ghi('B1_dien_tu', did('MAMTOF', ('2005', '2008'), ('2013', '2016')), P, 'WTO, trước và sau làn sóng nhà máy điện thoại', '2005–2008 so với 2013–2016')
ghi('B_thu_quan_ao', did('MACL', ('2005', '2008'), ('2013', '2016')), P, 'phép thử: quần áo', '2005–2008 so với 2013–2016')
ghi('B_thu_doi_truoc', did('MAMTOF', ('2001', '2004'), ('2005', '2008')), P, 'phép thử: dời về trước làn sóng', '2001–2004 so với 2005–2008')
for c, t in (('704', 'viet_nam'), ('764', 'thai_lan'), ('458', 'malaysia'), ('608', 'philippines'), ('360', 'indonesia')):
    for y in ('2008', '2016', '2024'): ghi(f'B_{t}_{y}', w(f'{c}.MAMTOF.000.A')[y]/1e3, 'tỷ USD', 'WTO, hàng văn phòng và viễn thông', y)
print('## C')
for y in [2018]+list(range(2020, 2026)):
    s = V.loc[f'{y}Q1':f'{y}Q4'].sum(); ghi(f'C_nhap_tren_100_{y}', 100*(s['nhap', 'dien_tu']+s['nhap', 'dien_thoai'])/(s['xuat', 'dien_tu']+s['xuat', 'dien_thoai']), 'USD nhập / 100 USD xuất, điện tử + điện thoại', 'Cục Thống kê', str(y))
ghi('C_nhap_tren_100_11t2026', 100*(243.6+10.4846)/(178.416+62.429), 'USD nhập / 100 USD xuất, điện tử + điện thoại', 'Cục Thống kê, báo cáo 11 tháng; nhập điện tử 243,6 theo Thanh Niên dẫn Cục Thống kê', '11 tháng 2026')
for y in (2018, 2024, 2025): ghi(f'C_xuat_{y}', V.loc[f'{y}Q1':f'{y}Q4'][[('xuat', 'dien_tu'), ('xuat', 'dien_thoai')]].sum().sum(), 'tỷ USD', 'điện tử + điện thoại', str(y))
ghi('C_phan_11t2026', 100*(178.416+62.429)/564.68, '% tổng xuất khẩu', 'điện tử + điện thoại, báo cáo 11 tháng', '11 tháng 2026')
ghi('C_gop_tang_11t2026', 100*(178.416*(1-1/1.839)+62.429*(1-1/1.18561))/(564.68*(1-1/1.31040)), '% mức tăng xuất khẩu', 'điện tử + điện thoại góp', '11 tháng 2026')
print('## P')
ore = w('PIORECR'); ore.index = pd.PeriodIndex(ore.index, freq='M'); oq = yoy(ore.groupby(ore.index.asfreq('Q')).mean()); coal = w('PCOALAU')
px = yoy(V['xuat', 'thep']/T['xuat', 'thep']); pn = yoy(V['nhap', 'thep']/T['nhap', 'thep']); cx = yoy(V['xuat', 'xi_mang']/T['xuat', 'xi_mang'])
lag = lambda s, k: pd.Series(s.values, index=s.index+k)
G = '% giá thép xuất khẩu / +1%'
hq('P1_chinh', px, F(o=oq, o1=lag(oq, 1)), G+' quặng', 'giá bình quân thép xuất theo quặng sắt quý này + quý trước', ['o', 'o1'])
hq('P1_truoc_2023', px[:'2022Q4'], F(o=oq, o1=lag(oq, 1)), G+' quặng', 'như P1, tới 2022', ['o', 'o1'], L=2); hq('P1_tu_2023', px['2023Q1':], F(o=oq, o1=lag(oq, 1)), G+' quặng', 'như P1, từ 2023', ['o', 'o1'], L=2)
hq('P2_theo_gia_nhap', px, F(n=pn), G+' giá thép nhập', 'theo giá bình quân thép nhập cùng quý')
hq('P2_truoc_2023', px[:'2022Q4'], F(n=pn), G+' giá thép nhập', 'như P2, tới 2022', L=2); hq('P2_tu_2023', px['2023Q1':], F(n=pn), G+' giá thép nhập', 'như P2, từ 2023', L=2)
hq('P_thu_quang_sau', px, F(s=lag(oq, -2), o=oq, o1=lag(oq, 1)), G+' quặng', 'phép thử: quặng hai quý sau', ['s'])
hq('P_thu_xi_mang', cx, F(o=oq, o1=lag(oq, 1)), '% giá xi măng, clanhke xuất / +1% quặng', 'phép thử: giá xi măng xuất khẩu', ['o', 'o1'])
c = pd.read_csv(D/'chi_so_gia_quy.csv').pivot(index='ky', columns='chuoi', values='so_cung_quy').dropna(subset=['gia_xuat_thep', 'gia_vat_lieu_xay_dung'])
ghi('P3_tuong_quan', np.corrcoef(c.gia_xuat_thep, c.gia_vat_lieu_xay_dung)[0, 1], 'hệ số tương quan', 'chỉ số giá vật liệu xây dựng với giá xuất thép, so cùng quý', f'{c.index[0]}–{c.index[-1]}', len(c)); 
if len(c) > 3: ghi('P3_do_doc', np.polyfit(c.gia_xuat_thep, c.gia_vat_lieu_xay_dung, 1)[0], '% giá vật liệu xây dựng / +1% giá thép xuất', 'hồi quy đơn, chỉ để xem', None, len(c))
for k in ('2018Q1', '2020Q2', '2021Q2', '2021Q4', '2022Q2', '2023Q4', '2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3'): ghi(f'P_gia_xuat_{k}', 1e3*V['xuat', 'thep'][k]/T['xuat', 'thep'][k]/1e0, 'USD/tấn', 'thép xuất khẩu, trị giá / tấn', k)
print('## Q')
q = pd.read_csv(D/'bieu_quy.csv'); q = q[q.loai == 'yoy'].pivot(index='ky', columns='chuoi', values='gia_tri')-100; q.index = Q(q.index)
S = '% sản lượng thép thanh / +1 điểm %'
hq('Q1_chinh', q.thep_thanh, F(x=q.xay_dung), S+' tăng trưởng xây dựng', 'so cùng quý'); hq('Q2_von_ngan_sach', q.thep_thanh, F(x=q.von_ngan_sach), S+' vốn ngân sách', 'so cùng quý')
bo = q.drop([pd.Period('2021Q3'), pd.Period('2021Q4')]); hq('Q3_bo_phong_toa', bo.thep_thanh, F(x=bo.xay_dung), S+' tăng trưởng xây dựng', 'bỏ quý 3, 4/2021'); hq('Q3_von_bo_phong_toa', bo.thep_thanh, F(x=bo.von_ngan_sach), S+' vốn ngân sách', 'bỏ quý 3, 4/2021')
hq('Q4_truoc_2024', q.thep_thanh[:'2023Q4'], F(x=q.xay_dung), S, 'trước 2024', L=2); hq('Q4_tu_2024', q.thep_thanh['2024Q1':], F(x=q.xay_dung), S, 'từ 2024', L=2)
hq('Q_xi_mang', q.xi_mang, F(x=q.xay_dung), '% sản lượng xi măng / +1 điểm %', 'xi măng'); hq('Q_thep_can', q.thep_can, F(x=q.xay_dung), '% sản lượng thép cán / +1 điểm %', 'thép cán')
hq('Q_thu_dien_thoai', q.dien_thoai, F(x=q.xay_dung), '% sản lượng điện thoại / +1 điểm %', 'phép thử'); hq('Q_thu_giay_da', q.giay_da, F(x=q.xay_dung), '% sản lượng giày da / +1 điểm %', 'phép thử')
print('## R')
N = pd.read_csv(D/'nhap_theo_nuoc.csv'); N['p'] = pd.PeriodIndex(N.nam.astype(str)+'-'+N.thang.astype(str).str.zfill(2), freq='M'); HH = {'thep': 'Sắt thép các loại'}
print(sorted(h for h in N.mat_hang.unique() if any(t in h for t in ('thép', 'Giấy', 'hất dẻo', 'ợi', 'im loại'))))
def G1(tr, sa, h, cot='luong'):
    d = N[(N.mat_hang == h)]; f = lambda p, tq: d[d.p.between(*p) & (d.nuoc.eq('CHND Trung Hoa') == tq) & (d.luong > 0)][cot].sum(); return f
KS = ['Giấy các loại', 'Chất dẻo nguyên liệu', 'Xơ, sợi dệt các loại', 'Kim loại thường khác']
def r_(tr, sa, h): f = G1(tr, sa, h); return 100*(np.log(f(sa, True)/f(sa, False))-np.log(f(tr, True)/f(tr, False)))
kk = lambda *a: tuple(pd.Period(i, 'M') for i in a)
for id, tr, sa, t in (('R1_chinh', kk('2024-03', '2025-02'), kk('2025-08', '2026-09'), 'như G1_chinh của nhóm trung-quoc-viet-nam'), ('R_thu_doi_mot_nam', kk('2023-03', '2024-02'), kk('2024-08', '2025-02'), 'phép thử: dời một năm')):
    ghi(id, r_(tr, sa, 'Sắt thép các loại')-np.mean([r_(tr, sa, h) for h in KS]), 'điểm log ×100, lượng Trung Quốc / nơi khác', t, f'{tr[0]}–{tr[1]} so với {sa[0]}–{sa[1]}')
for ten, p in (('truoc', kk('2024-03', '2025-02')), ('sau', kk('2025-08', '2026-09'))):
    f = G1(None, None, 'Sắt thép các loại'); u = G1(None, None, 'Sắt thép các loại', 'nghin_usd')
    ghi(f'R_phan_tq_{ten}', 100*f(p, True)/(f(p, True)+f(p, False)), '% số tấn thép nhập', 'Trung Quốc trong các nước có trong biểu', f'{p[0]}–{p[1]}')
    ghi(f'R_gia_tq_{ten}', 1e3*u(p, True)/f(p, True), 'USD/tấn', 'thép nhập từ Trung Quốc', f'{p[0]}–{p[1]}'); ghi(f'R_gia_khac_{ten}', 1e3*u(p, False)/f(p, False), 'USD/tấn', 'thép nhập từ nơi khác', f'{p[0]}–{p[1]}')
print('## kể'); t = lambda c, h, y, m1, m2: x[(x.chieu == c) & (x.hang == h) & (x.nam == y) & x.thang.between(m1, m2)].tan.sum()/1e6
for y in (2018, 2021, 2024, 2025): ghi(f'K_nhap_thep_{y}', t('nhap', 'thep', y, 1, 12), 'triệu tấn', 'Cục Thống kê', str(y)); ghi(f'K_xuat_thep_{y}', t('xuat', 'thep', y, 1, 12), 'triệu tấn', 'Cục Thống kê', str(y))
gx = pd.ExcelFile(B/'tai/b/2026-09.xlsx')
def chi(sheet, ten): d = gx.parse(sheet, header=None); r = next(i for i in d.index if any(isinstance(v, str) and ten in v for v in d.iloc[i])); v = pd.to_numeric(d.iloc[r], errors='coerce').dropna().tolist(); return v[0]-100, v[2]-100
for id, sh, ten in (('dien_tu', '35.Gia XK', 'Máy vi tính'), ('dien_thoai', '35.Gia XK', 'Điện thoại và'), ('thep_xuat', '35.Gia XK', 'Sắt thép'), ('thep_nhap', '36.Gia NK', 'Sắt thép'), ('dau_vao_xay_dung', '34.Gia NVL', 'xây dựng chuyên dụng')):
    a_, b_ = chi(sh, ten); ghi(f'K_gia_{id}_q3', a_, '% so cùng kỳ', 'chỉ số giá của Cục Thống kê', 'quý 3/2026'); ghi(f'K_gia_{id}_9t', b_, '% so cùng kỳ', 'chỉ số giá của Cục Thống kê', '9 tháng 2026')
pc = lambda s, k: 100*(np.exp(s[pd.Period(k)]/100)-1)
for k in ('2023Q1', '2026Q3'): ghi(f'K_xuat_dien_tu_thoai_{k}', pc(e, k), '% so cùng quý', 'điện tử + điện thoại, Cục Thống kê', k)
for k in ('2023Q1', '2026Q1'): ghi(f'K_han_dai_{k}', pc(kd, k), '% so cùng quý', 'xuất khẩu Hàn Quốc + Đài Loan, WTO', k)
for y in ('2023', '2024'): ghi(f'K_dien_tu_nam_{y}', 100*(w('704.MAMTOF.000.A')[y]/w('704.MAMTOF.000.A')[str(int(y)-1)]-1), '% so năm trước', 'hàng văn phòng, viễn thông, WTO', y); ghi(f'K_chip_the_gioi_{y}', 100*(w('000.MAMTOTIC.000.A')[y]/w('000.MAMTOTIC.000.A')[str(int(y)-1)]-1), '% so năm trước', 'mạch tích hợp toàn cầu, WTO', y)
ghi('B_gap_viet_nam', w('704.MAMTOF.000.A')['2016']/w('704.MAMTOF.000.A')['2008'], 'lần', 'xuất khẩu hàng điện tử 2016 / 2008', '2008–2016')
bn = lambda y: sum(w(f'{c}.MAMTOF.000.A')[y] for c in ('764', '458', '608', '360')); ghi('B_gap_bon_nuoc', bn('2016')/bn('2008'), 'lần', 'Thái Lan, Malaysia, Philippines, Indonesia cộng lại, 2016 / 2008', '2008–2016')
ghi('K_vi_du_nha_thap', 0.10*10, '% chi phí nhà', 'giả định thép chiếm 10% (e37), giá thép tăng 10%'); ghi('K_vi_du_nha_cao', 0.15*10, '% chi phí nhà', 'giả định thép chiếm 15% (e36), giá thép tăng 10%')
for k in ('2024Q1', '2024Q2', '2026Q3'): ghi(f'K_thep_thanh_{k}', q.thep_thanh[pd.Period(k)], '% so cùng quý', 'sản lượng thép thanh, thép góc', k)
ghi('K_xay_dung_2026Q3', q.xay_dung[pd.Period('2026Q3')], '% so cùng quý', 'tăng trưởng xây dựng, giá so sánh', '2026Q3')
ghi('K_quang_2021Q2', ore['2021-04':'2021-06'].mean(), 'USD/tấn', 'quặng sắt, IMF', '2021Q2'); ghi('K_quang_2025Q2', ore['2025-04':'2025-06'].mean(), 'USD/tấn', 'quặng sắt, IMF', '2025Q2')
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), so=so), open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
