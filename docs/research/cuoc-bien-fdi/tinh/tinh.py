"""Tính mọi con số cho thẻ 32, 33. Chạy: python3 tinh/tinh.py"""
import csv, hashlib, json, math
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parent.parent; D = B/'du-lieu'; SO = []
def doc(t): return list(csv.DictReader(open(D/t)))
def ghi(id, v, dv, cach, ky, n, thap=None, cao=None, kieu=None, ghi_chu=None):
    r = dict(id=id, gia_tri=round(float(v), 4), don_vi=dv, cach=cach, ky=ky, n=int(n), khong_chac=dict(thap=None if thap is None else round(float(thap), 4), cao=None if cao is None else round(float(cao), 4), kieu=kieu), dung_ket_noi=False)
    if ghi_chu: r['ghi_chu'] = ghi_chu
    SO.append(r)
pt = lambda x: (math.exp(x)-1)*100
# ---------- Thẻ 32
c = {}
for r in doc('cuoc_duc.csv'): c.setdefault((r['bo'], r['chuoi']), {})[r['ky']] = float(r['gia_tri'])
M = lambda s: c[('61311BM004', f'DG.{s}.PRE028')]
aV, aR = M('EING.ASIEN-AUSTRAL'), M('AUSG.ASIEN-AUSTRAL'); mV, mR = M('EING.AMERIKA'), M('AUSG.AMERIKA'); pV, pR = M('EING.AFRIKA'), M('AUSG.AFRIKA')
ks = sorted(aV); ix = {k: i for i, k in enumerate(ks)}
L = lambda d: np.array([math.log(d[k]) if d.get(k, 0) > 0 else np.nan for k in ks])
chau_a = (L(aV)+L(aR))/2; chau_my = (L(mV)+L(mR))/2; phi = (L(pV)+L(pR))/2
hieu = {'C1': chau_a-chau_my, 'C1b': L(aV)-L(mV), 'C1c': L(aR)-L(mR), 'C1e_chau_phi': phi-chau_my}
def buoc(x, i, truoc=3, sau=3): return np.mean(x[i:i+sau])-np.mean(x[i-truoc-1:i-1])   # bỏ một tháng ở giữa (12/2023)
i0 = ix['2024-01']
for ten, x in hieu.items():
    v = buoc(x, i0)
    gia = [(ks[i], buoc(x, i)) for i in range(5, len(ks)-3) if '2007-01' <= ks[i] <= '2023-06']
    g = np.array([b for _, b in gia]); q = np.quantile(np.abs(g), .95)
    ghi(f'{ten}_bien_do', pt(v), '% cước tuyến Á đắt lên hơn tuyến Mỹ', 'log(Á)−log(Mỹ), 1–3/2024 so 9–11/2023', '9/2023–3/2024', 6, pt(v-q), pt(v+q), 'cộng trừ mức 95% của các tháng giả')
    ghi(f'{ten}_gia_95', pt(q), '%', '95% trị tuyệt đối của cùng phép ở mọi tháng 2007–6/2023', '2007–2023', len(g))
    ghi(f'{ten}_ty_le_gia_lon_hon', np.mean(np.abs(g) >= abs(v))*100, '% số tháng giả', 'như trên', '2007–2023', len(g))
    g2 = np.array([b for k, b in gia if not '2020-01' <= k <= '2023-06'])
    ghi(f'{ten}_gia_95_bo_2020_23', pt(np.quantile(np.abs(g2), .95)), '%', 'bỏ 2020–2023', '2007–2019', len(g2))
v6 = buoc(hieu['C1'], i0, 3, 6); g6 = np.array([buoc(hieu['C1'], i, 3, 6) for i in range(5, len(ks)-6) if '2007-01' <= ks[i] <= '2023-03'])
ghi('C1d_6thang', pt(v6), '%', '1–6/2024 so 9–11/2023', '2023–2024', 9, pt(v6-np.quantile(np.abs(g6), .95)), pt(v6+np.quantile(np.abs(g6), .95)), 'mức 95% tháng giả')
v12 = np.mean(hieu['C1'][ix['2024-07']:ix['2024-12']+1])-np.mean(hieu['C1'][ix['2023-09']:ix['2023-11']+1]); ghi('X_7_12_2024', pt(v12), '%', '7–12/2024 so 9–11/2023, nghĩ ra sau', '2023–2024', 9)
for ten, x in (('a_vao', L(aV)), ('a_ra', L(aR)), ('my_vao', L(mV)), ('my_ra', L(mR)), ('phi_vao', L(pV)), ('phi_ra', L(pR))):
    ghi(f'C1_rieng_{ten}', pt(buoc(x, i0)), '% thay đổi của riêng tuyến', '1–3/2024 so 9–11/2023', '2023–2024', 6)
    n = np.mean(x[ix['2025-12']:ix['2026-02']+1])
    ghi(f'C2_{ten}_4_6', pt(np.mean(x[ix['2026-04']:ix['2026-06']+1])-n), '%', '4–6/2026 so 12/2025–2/2026', '2026', 6)
    ghi(f'C2_{ten}_7_9', pt(np.mean(x[ix['2026-07']:ix['2026-09']+1])-n), '%', '7–9/2026 so 12/2025–2/2026', '2026', 6)
tong = c[('61311BM001', 'DG.PRE028')]; T = L(tong)
n = np.mean(T[ix['2025-12']:ix['2026-02']+1]); ghi('C2_chung_7_9', pt(np.mean(T[ix['2026-07']:ix['2026-09']+1])-n), '%', 'cước tàu chợ chung, 7–9/2026 so 12/2025–2/2026', '2026', 6)
i0h = hieu['C1']; ghi('C2_hieu_7_9', pt(np.mean(i0h[ix['2026-07']:ix['2026-09']+1])-np.mean(i0h[ix['2025-12']:ix['2026-02']+1])), '%', 'châu Á trừ châu Mỹ', '2026', 6)
ghi('C_hien_nay_so_dinh', tong['2026-09']/max(tong.values())*100-100, '% so đỉnh', 'cước chung 9/2026 so tháng cao nhất từ 2006', '2006–2026', len(tong), ghi_chu='đỉnh: '+max(tong, key=tong.get))
ghi('C_dinh_so_2019', max(tong.values())/np.mean([tong[k] for k in tong if k[:4] == '2019']), 'lần', 'đỉnh so trung bình 2019', '2019–2022', 13)
x = L(aV)
for id, a, b in (('X_a_vao_8_2024_toi_10_2025', '2024-08', '2025-10'), ('X_a_vao_10_2023_toi_10_2025', '2023-10', '2025-10'), ('X_a_vao_8_2024_toi_9_2026', '2024-08', '2026-09')):
    ghi(id, pt(x[ix[b]]-x[ix[a]]), '% cước châu Á vào Đức', f'{b} so {a}, nghĩ ra sau khi thấy số', f'{a}–{b}', 2)
# C3
def nw(y, X, t=4):
    X = np.column_stack([np.ones(len(y)), X]); b = np.linalg.solve(X.T@X, X.T@y); u = y-X@b; S = (X*u[:, None]).T@(X*u[:, None])
    for l in range(1, t+1):
        G = (X[l:]*u[l:, None]).T@(X[:-l]*u[:-l, None]); S += (1-l/(t+1))*(G+G.T)
    XX = np.linalg.inv(X.T@X); V = XX@S@XX*len(y)/(len(y)-X.shape[1]); return b, np.sqrt(np.diag(V)), 1-u@u/((y-y.mean())@(y-y.mean()))
qF = {k: v for k, v in c[('61311BV001', 'DG.PRE028')].items()}; qH = {r['ky']: float(r['gia_tri']) for r in doc('hang_hoa_my.csv') if r['gia_tri'] not in ('NA', '')}
lui = lambda k, n: f'{(int(k[:4])*4+int(k[-1])-1+n)//4}-Q{(int(k[:4])*4+int(k[-1])-1+n)%4+1}'
yF = {k: math.log(qF[k]/qF[lui(k, -4)])*100 for k in qF if lui(k, -4) in qF}; yH = {k: math.log(qH[k]/qH[lui(k, -4)])*100 for k in qH if lui(k, -4) in qH}
def c3(id, ky, tre=0, bo=()):
    K = [k for k in ky if k in yF and lui(k, tre) in yH and not any(k.startswith(b) for b in bo)]
    b, s, r2 = nw(np.array([yF[k] for k in K]), np.array([yH[lui(k, tre)] for k in K]))
    ghi(id, b[1], '% cước / +1% tiêu dùng hàng hóa Mỹ', f'hồi quy thay đổi 4 quý, trễ {tre}, Newey–West 4', f'{K[0]}–{K[-1]}', len(K), b[1]-1.96*s[1], b[1]+1.96*s[1], '95%', f'R2={r2:.2f}')
KQ = sorted(yF)
c3('C3_cung_quy', KQ); c3('C3_quy_truoc', KQ, -1); c3('C3_2quy_truoc', KQ, -2); c3('C3_gia_quy_sau', KQ, 1); c3('C3_gia_2quy_sau', KQ, 2); c3('C3_bo_2020_22', KQ, 0, ('2020', '2021', '2022')); c3('C3_bo_2020_22_truoc', KQ, -1, ('2020', '2021', '2022')); c3('C3_toi_2019', [k for k in KQ if k < '2020'])
# C4
P = doc('phi_van_tai_nhap.csv')
for r in P: ghi(f"C4a_{r['ky']}", float(r['phi'])/float(r['nhap'])*100, '% trị giá hàng nhập', 'phí vận tải và bảo hiểm / kim ngạch nhập, Cục Thống kê', r['ky'], 1)
O = [r for r in doc('cif_fob_oecd.csv') if r['nam'] == '2022']
for r in O: ghi(f"C4b_{r['nuoc_mua']}_{r['hs4']}", r['gia_tri'], '% giá tới nơi', 'biên CIF–FOB của OECD, có phần ước bằng mô hình', '2022', 1, ghi_chu=r['ten'])
for nuoc in ('USA', 'DEU', 'JPN'):
    v = [float(r['gia_tri']) for r in O if r['nuoc_mua'] == nuoc]; ghi(f'C4b_{nuoc}_trung_vi', np.median(v), '% giá tới nơi', 'trung vị các mặt hàng đã chọn', '2022', len(v), min(v), max(v), 'thấp nhất–cao nhất')
for h, t in (('9403', 'noi_that'), ('6404', 'giay_vai'), ('6109', 'ao_thun'), ('8471', 'may_tinh')):
    m = [float(r['gia_tri']) for r in O if r['nuoc_mua'] == 'USA' and r['hs4'] == h][0]; ghi(f'C4c_{t}_cuoc_tang_50', m*.5, '% giá tới cảng Mỹ', 'biên CIF–FOB × 50%, nếu người mua trả hết', '2022', 1)
    ghi(f'C4c_{t}_cuoc_gap_doi', m, '% giá tới cảng Mỹ', 'biên CIF–FOB × 100%', '2022', 1)
ghi('C4c_nhap_cuoc_tang_50', 3.17*.5, '% giá hàng nhập', 'phần phí 3,17% × 50%', '2023–2026', 1)
# ---------- Thẻ 33
W = {}
for r in doc('fdi_wb.csv'): W.setdefault((r['nuoc'], r['chi_so']), {})[int(r['nam'])] = float(r['gia_tri'])
N = 'VNM THA MYS IDN PHL IND BGD KHM'.split()
def f1(ma, a, b, log=False, bo=()):
    d = {}
    for n in N:
        x = W[(n, ma)]; tb = lambda ks: np.mean([(math.log(x[k])*100 if log else x[k]) for k in ks if k in x and k not in bo and (not log or x[k] > 0)])
        d[n] = tb(b)-tb(a)
    return {n: d[n]-np.mean([d[m] for m in N if m != n]) for n in N}, d
gd = 'BX.KLT.DINV.WD.GD.ZS'
for id, ma, a, b, lg, bo in (('F1_phan_tram_gdp', gd, range(2013, 2018), range(2018, 2025), False, ()), ('F1b_do_la_log', 'BX.KLT.DINV.CD.WD', range(2013, 2018), range(2018, 2025), True, ()), ('F1c_bo_2020_21', gd, range(2013, 2018), range(2018, 2025), False, (2020, 2021)), ('F1d_moc_gia_2013', gd, range(2008, 2013), range(2013, 2018), False, ()), ('X_F1_do_la_moc_gia_2013', 'BX.KLT.DINV.CD.WD', range(2008, 2013), range(2013, 2018), True, ())):
    r, d = f1(ma, a, b, lg, bo); s = sorted(N, key=lambda n: -r[n]); g = [r[n] for n in N if n != 'VNM']
    ghi(id, r['VNM'], 'điểm log ×100' if lg else 'điểm % GDP', 'Việt Nam trừ trung bình 7 nước', f'{a[0]}–{b[-1]}', 8, min(g), max(g), 'khoảng của 7 nước giả', 'xếp: '+' '.join(f'{n} {r[n]:.2f}' for n in s))
    ghi(id+'_hang', s.index('VNM')+1, 'thứ hạng trong 8', 'như trên', '', 8); ghi(id+'_tu_than', d['VNM'], 'như trên', 'riêng Việt Nam', '', 1)
x = W[('VNM', gd)]
for k in (2017, 2024, 2025): ghi(f'F_vn_fdi_gdp_{k}', x[k], '% GDP', 'World Bank', str(k), 1) if k in x else None
Y = {int(r['nam']): (float(r['dang_ky']), float(r['thuc_hien'])) for r in doc('fdi_dang_ky_thuc_hien.csv')}
def f2(id, a, b=2025):
    K = [k for k in range(a, b+1) if k-2 in Y]; dl = lambda k, j: math.log(Y[k][j]/Y[k-1][j])*100
    y = np.array([dl(k, 1) for k in K]); X = np.column_stack([[dl(k, 0) for k in K], [dl(k-1, 0) for k in K]]); b_, s, r2 = nw(y, X, 2)
    ghi(id+'_cung_nam', b_[1], '% thực hiện / +1% đăng ký', 'hồi quy thay đổi log, có năm trước', f'{K[0]}–{K[-1]}', len(K), b_[1]-1.96*s[1], b_[1]+1.96*s[1], '95%', f'R2={r2:.2f}'); ghi(id+'_nam_truoc', b_[2], '% thực hiện / +1% đăng ký năm trước', 'như trên', f'{K[0]}–{K[-1]}', len(K), b_[2]-1.96*s[2], b_[2]+1.96*s[2], '95%')
f2('F2_1995', 1995); f2('F2_2010', 2010)
K = range(2010, 2026); ng = [k for k in K if (Y[k][0]-Y[k-1][0])*(Y[k][1]-Y[k-1][1]) < 0]; ghi('F2_so_nam_nguoc', len(ng), 'năm trên 16', 'đăng ký và thực hiện đi ngược chiều', '2010–2025', 16, ghi_chu=str(ng))
tl = [Y[k][1]/Y[k][0]*100 for k in range(2016, 2026)]; ghi('F2_ty_le_2016_2025', sum(Y[k][1] for k in range(2016, 2026))/sum(Y[k][0] for k in range(2016, 2026))*100, '% đăng ký', 'tổng thực hiện / tổng đăng ký, có góp vốn mua cổ phần', '2016–2025', 10, min(tl), max(tl), 'năm thấp nhất–cao nhất')
ghi('F2_11t_2026', 26.80/58.11*100, '% đăng ký', 'như trên', '11 tháng 2026', 1)
ghi('F2_tang_2017_2025', pt(math.log(Y[2025][1]/Y[2017][1])), '%', 'thực hiện 2025 so 2017', '2017–2025', 2); ghi('F2_thuc_hien_tang_2010_2017_nam', pt(math.log(Y[2017][1]/Y[2010][1])/7), '%/năm', 'vốn thực hiện', '2010–2017', 8); ghi('F2_thuc_hien_tang_2017_2025_nam', pt(math.log(Y[2025][1]/Y[2017][1])/8), '%/năm', 'vốn thực hiện', '2017–2025', 9)
for r in doc('von_moi_theo_nuoc.csv'):
    t = float(r['tong_moi']); g = lambda k: float(r[k]) if r[k] else None
    if g('trung_quoc') is not None: ghi(f"F3_tq_hk_{r['ky']}", (g('trung_quoc')+g('hong_kong'))/t*100, '% vốn cấp mới', 'Trung Quốc cộng Hồng Công', r['ky'], 1)
    if g('nhat') is not None and g('han') is not None: ghi(f"F3_nhat_han_{r['ky']}", (g('nhat')+g('han'))/t*100, '% vốn cấp mới', 'Nhật cộng Hàn', r['ky'], 1)
json.dump(dict(phuong_phap_sha256=hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), so=SO), open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for r in SO: print(r['id'], r['gia_tri'], r['don_vi'], r['khong_chac']['thap'], r['khong_chac']['cao'], r['n'], r.get('ghi_chu', ''))
