"""Mọi phép tính của thẻ 24, 25 theo phuong-phap.md. Ghi ket-qua.json. Chạy sau 1_gom.py."""
import json, hashlib, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings('ignore')
B = Path(__file__).resolve().parents[1]; K = B.parent; SO = []
def them(id, v, dv, cach, ky=None, n=None, kc=None, gc=None):
    SO.append({'id': id, 'gia_tri': None if v is None else round(float(v), 4), 'don_vi': dv, 'cach': cach, 'ky': ky, 'n': None if n is None else int(n), 'khong_chac': kc, 'dung_ket_noi': False, **({'ghi_chu': gc} if gc else {})})
def ci(b, s, k): return {'thap': round(float(b-1.96*s), 4), 'cao': round(float(b+1.96*s), 4), 'kieu': '95%, '+k}
def hq(y, X, tu, den, dem, nw=6, huber=False, nhom=None):
    """y theo các cột X; dem = tên cột cần cộng hệ số."""
    D = pd.concat([y.rename('y'), X], axis=1).loc[tu:den].dropna(); Z = sm.add_constant(D.drop(columns='y'))
    r = sm.RLM(D.y, Z).fit() if huber else sm.OLS(D.y, Z).fit(cov_type='HAC', cov_kwds={'maxlags': nw})
    c = np.array([1. if q in dem else 0. for q in Z.columns]); V = np.asarray(r.cov_params())
    return float(c@r.params.values), float(np.sqrt(c@V@c)), r, D
def ghi(id, y, X, tu, den, dem, dv, cach, **kw):
    b, s, r, D = hq(y, X, tu, den, dem, **kw); them(id, b, dv, cach, f'{D.index[0]}–{D.index[-1]}', len(D), ci(b, s, 'Huber' if kw.get('huber') else 'Newey-West'), kw.get('gc')); return b, s, r, D
dl = lambda s, k=1: 100*np.log(s).diff(k)
L = lambda s, n, p: pd.concat({f'{p}{k}': s.shift(k) for k in range(n+1)}, axis=1)
F = lambda s, ks, p='F': pd.concat({f'{p}{k}': s.shift(-k) for k in ks}, axis=1)
J = lambda *a: pd.concat(a, axis=1)
t = pd.read_csv(B/'du-lieu/ty_gia_thang.csv', index_col='ky').drop(columns=['nguon', 'dia_chi'])
A, Z = '2016-01', '2026-11'; G = [('2016_2021', '2016-01', '2021-12'), ('2022_2026', '2022-01', Z)]
KH = ['thb', 'myr', 'sgd', 'krw', 'twd', 'inr']
cny, vnd, giau, rong = dl(t.cny), dl(t.vnd), dl(t.usd_nuoc_giau), dl(t.usd_rong)
# ---- A
dv = '% USD/CNY / +1% USD thế giới'; X = L(giau, 3, 'u'); u = list(X)
ghi('A1_chinh', cny, X, A, Z, u, dv, 'tổng 4 tháng, USD đo với các nước giàu')
ghi('A2_12_thang', dl(t.cny, 12), dl(t.usd_nuoc_giau, 12).to_frame('u'), A, Z, ['u'], dv, 'thay đổi 12 tháng', nw=12)
ghi('A3_huber', cny, X, A, Z, u, dv, 'như A1, chống số lạ', huber=True)
for g, a, z in G: ghi(f'A4_{g}', cny, X, a, z, u, dv, 'như A1, riêng giai đoạn')
ghi('A5_ro_rong', cny, L(rong, 3, 'u'), A, Z, u, dv, 'như A1, rổ rộng (có nhân dân tệ trong rổ)')
_, _, r, D = hq(cny, X, A, Z, u); them('A1_R2', r.rsquared, 'tỷ lệ', 'phần biến động tháng của USD/CNY mà USD giải thích được', None, len(D))
f = F(giau, (1, 2, 3)); ghi('A_thu_usd_thang_sau', cny, J(X, f), A, Z, list(f), dv, 'USD của 1–3 tháng SAU; phải gần 0')
# ---- B
dv = '% USD/CNY / chênh lệch lãi suất rộng thêm 1 điểm %'
for k in ('3m', '10y'):
    d = (t[f'my_{k}']-t[f'cn_{k}']); X2 = J(L(d.diff(), 3, 'd'), X); dd = [f'd{i}' for i in range(4)]; z0 = d.last_valid_index()
    ghi('B1_3_thang' if k == '3m' else 'B2_10_nam', cny, X2, A, z0, dd, dv, f'thay đổi chênh lệch {k}, tổng 4 tháng, đã trừ USD thế giới')
    ghi(f'B_{k}_khong_tru_usd', cny, L(d.diff(), 3, 'd'), A, z0, dd, dv, 'như trên, chưa trừ USD thế giới')
    ghi(f'B_{k}_thu_baht', dl(t.thb), X2, A, z0, dd, '% USD/THB / +1 điểm %', 'thay tệ bằng baht Thái; phải gần 0')
    for g, a, z in G: ghi(f'B_{k}_{g}', cny, X2, a, min(z, z0), dd, dv, 'riêng giai đoạn')
    them(f'chenh_{k}_moi_nhat', d.dropna().iloc[-1], 'điểm %', f'lãi suất Mỹ trừ Trung Quốc, {k}', z0, 1); them(f'chenh_{k}_dau_2025', d['2025-01'], 'điểm %', f'lãi suất Mỹ trừ Trung Quốc, {k}', '2025-01', 1)
d = t.my_3m-t.cn_3m; ghi('B3_muc_doan_3_thang', dl(t.cny, 3).shift(-3), d.to_frame('d'), A, d.last_valid_index(), ['d'], '% USD/CNY 3 tháng sau / +1 điểm % mức chênh', 'mức chênh hôm nay với thay đổi tỷ giá 3 tháng sau', nw=6)
# ---- C
n = pd.read_csv(B/'du-lieu/ty_gia_ngay.csv', index_col='ngay').drop(columns=['nguon', 'dia_chi']); n = np.log(n[['cny']+KH].dropna())*100
SK = [('2015_08_11', '2015-08-11', 1, 'đổi cách đặt mốc'), ('2021_05_31', '2021-05-31', 1, 'tăng dự trữ 5→7%'), ('2021_12_09', '2021-12-09', 1, 'tăng 7→9%'), ('2022_04_25', '2022-04-25', -1, 'giảm 9→8%'), ('2022_09_05', '2022-09-05', -1, 'giảm 8→6%'), ('2023_09_01', '2023-09-01', -1, 'giảm 6→4%'), ('2026_11_03', '2026-11-03', 1, 'tăng 4→6%')]
dung = 0; kl = n.cny-n[KH].mean(axis=1)
for id, ng, h, ten in SK:
    i = n.index.searchsorted(ng); i0, i1 = i-1, min(i+1 if n.index[i] == ng else i, len(n)-1)
    v = kl.iloc[i1]-kl.iloc[i0]; s = kl.diff(2).iloc[i0-59:i0+1].std(); dung += v*h > 0
    them(f'C1_{id}', v, '% USD/CNY so với 6 đồng châu Á', f'{ten}; {n.index[i0]} tới {n.index[i1]}; hướng chờ đợi: {"tăng" if h > 0 else "giảm"}', ng, 1, None, f'bằng {v/s:.2f} lần độ lệch chuẩn 2 phiên; riêng USD/CNY đổi {n.cny.iloc[i1]-n.cny.iloc[i0]:.2f}%')
them('C1_so_lan_dung_huong', dung, f'lần trên {len(SK)}', 'đi đúng hướng chờ đợi', None, len(SK), None, 'ngày đổi dự trữ ngoại tệ lấy từ bản tóm tắt tìm kiếm, chưa mở nguồn gốc')
for g, a, z in [('2016_2026', A, Z)]+G:
    them(f'C2_do_rung_cny_{g}', cny[a:z].std(), '%/tháng', 'độ lệch chuẩn', f'{a}–{z}', len(cny[a:z])); them(f'C2_do_rung_trung_vi_{g}', np.median([dl(t[c])[a:z].std() for c in KH]), '%/tháng', 'trung vị sáu đồng châu Á', f'{a}–{z}', 6)
for y, a, z in ((2025, '2024-12', '2025-12'), (2026, '2025-12', '2026-11')):
    them(f'nam_{y}_cny', 100*(t.cny[z]/t.cny[a]-1), '% USD/CNY', f'{z} so với {a}, bình quân tháng', None, 1); them(f'nam_{y}_vnd', 100*(t.vnd[z]/t.vnd[a]-1), '% USD/VND', f'{z} so với {a}, bình quân tháng', None, 1); them(f'nam_{y}_usd', 100*(t.usd_nuoc_giau[z]/t.usd_nuoc_giau[a]-1), '% USD', 'so với các nước giàu', None, 1)
    q = (t.vnd/t.cny); them(f'nam_{y}_dong_tren_te', 100*(q[z]/q[a]-1), '% số đồng đổi một nhân dân tệ', f'{z} so với {a}', None, 1)
them('dong_tren_te_moi', t.vnd['2026-11']/t.cny['2026-11'], 'đồng / 1 nhân dân tệ', 'chia hai tỷ giá bình quân tháng 11/2026', '2026-11', 1)
# ---- D
dv = '% USD/VND / +1% USD/CNY'
U2 = L(giau, 2, 'u'); cc = ['c0', 'c1']; kv = pd.concat([dl(t[c]) for c in KH], axis=1).mean(axis=1)
X1 = J(L(cny, 1, 'c'), U2); X2 = J(X1, L(kv, 1, 'k'))
ghi('D0_chua_tru_gi', vnd, L(cny, 1, 'c'), A, Z, cc, dv, 'chưa trừ gì'); ghi('D1_tru_usd', vnd, X1, A, Z, cc, dv, 'trừ USD thế giới')
ghi('D2_chinh', vnd, X2, A, Z, cc, dv, 'trừ USD và trung bình sáu đồng châu Á')
for g, a, z in G: ghi(f'D3_{g}', vnd, X2, a, z, cc, dv, 'như D2, riêng giai đoạn')
ghi('D2_huber', vnd, X2, A, Z, cc, dv, 'như D2, chống số lạ', huber=True)
f = F(cny, (1, 2)); ghi('D_thu_te_thang_sau', vnd, J(X2, f), A, Z, list(f), dv, 'nhân dân tệ của 1–2 tháng SAU; phải gần 0')
for c in KH:
    kk = pd.concat([dl(t[q]) for q in KH if q != c]+[cny], axis=1).mean(axis=1); ghi(f'D_thay_{c}', vnd, J(L(dl(t[c]), 1, 'c'), U2, L(kk, 1, 'k')), A, Z, cc, f'% USD/VND / +1% USD/{c.upper()}', 'như D2, thay nhân dân tệ bằng đồng khác')
W = pd.concat([cny, vnd], axis=1, keys=['c', 'v'])[A:Z].dropna(); y = W[W.c >= 1.5]; them('D4_thang_te_yeu_vnd', y.v.mean(), '% USD/VND', 'trung bình các tháng USD/CNY tăng từ 1,5%: '+', '.join(f'{i} (tệ {a:.1f}, đồng {b:.1f})' for i, a, b in zip(y.index, y.c, y.v)), None, len(y)); y2 = W[W.c < 1.5]; them('D4_thang_khac_vnd', y2.v.mean(), '% USD/VND', 'trung bình các tháng còn lại', None, len(y2))
them('D4_so_thang_dong_mat_gia', (y.v > 0).sum(), f'tháng trên {len(y)}', 'tháng tệ yếu mạnh mà đồng cũng mất giá', None, len(y))
them('D_tuong_quan', W.corr().iloc[0, 1], 'hệ số', 'tương quan thay đổi tháng USD/CNY và USD/VND', f'{A}–{Z}', len(W))
# ---- dữ liệu thương mại
x = pd.read_csv(B/'du-lieu/nhap_nuoc_mat_hang.csv'); x['ky'] = x.nam.astype(str)+'-'+x.thang.map('{:02d}'.format); TQ = 'CHND Trung Hoa'
o = pd.read_csv(K/'xuatkhau/du-lieu/xuat_khau_nuoc_mat_hang.csv'); o['ky'] = o.nam.astype(str)+'-'+o.thang.map('{:02d}'.format)
l = pd.read_csv(B/'du-lieu/imf_dai.csv', index_col='ky').drop(columns=['nguon', 'dia_chi'])
def tong_xk(y):
    d = pd.read_excel(K/f'xuatkhau/tai/V01-{y}.xls', header=None); v = pd.to_numeric(d.iloc[5, 1:], errors='coerce'); v = v[v > 1e7].tolist()[:9 if y == 2026 else 12]
    return {f'{y}-{i+1:02d}': q/1e3 for i, q in enumerate(v)}
XK = pd.Series({**tong_xk(2024), **tong_xk(2025), **tong_xk(2026)})
s = lambda b, ng, mh='TONG': b[(b.nuoc == ng) & (b.mat_hang == mh)].groupby('ky').nghin_usd.sum()/1e3
nc = l['VN.TMG_CIF_USD.CN'].copy(); xt = l['VN.TXG_FOB_USD.W00'].copy(); xc = l['VN.TXG_FOB_USD.CN'].copy()
them('noi_chuoi_xk', 100*(XK['2025-01':'2025-05'].sum()/xt['2025-01':'2025-05'].sum()-1), '%', 'xuất khẩu theo Cục Thống kê so với IMF, 1–5/2025; kiểm chỗ nối', None, 5)
nc = nc.dropna().combine_first(s(x, TQ)); xt = xt.dropna().combine_first(XK); xc = xc.dropna().combine_first(s(o, TQ))
Q = lambda v: v.groupby(pd.PeriodIndex(v.index, freq='M').asfreq('Q')).agg(['sum', 'count']).query('count==3')['sum']
yoy = lambda v: 100*np.log(v).diff(4)
def P(v): v = v.copy(); v.index = v.index.astype(str); return v
# hai nguồn ghi mức xuất khẩu lệch nhau, nên nhịp tăng tính riêng từng nguồn: IMF tới 2024, Cục Thống kê từ 2025
xc_nso = s(o, TQ); xk_imf = P(yoy(Q((l['VN.TXG_FOB_USD.W00']-l['VN.TXG_FOB_USD.CN']).dropna()))); xk_nso = P(yoy(Q((XK-xc_nso).dropna()))).dropna()
nk = P(yoy(Q(nc))); xk = pd.concat([xk_imf[:'2024Q4'], xk_nso['2025Q1':]]); xk_noi = P(yoy(Q((xt-xc).dropna())))
cnx = P(yoy(Q((l['CN.TXG_FOB_USD.W00']-l['CN.TXG_FOB_USD.VN']).dropna()))) if 'CN.TXG_FOB_USD.W00' in l else None
dv = '% nhập từ Trung Quốc / +1% xuất khẩu'
ghi('E1_chinh', nk, xk.to_frame('x'), '2011Q1', '2026Q3', ['x'], dv, 'theo quý, so cùng quý năm trước; xuất khẩu không kể sang Trung Quốc', nw=4)
if cnx is not None: ghi('E2_tru_xk_trung_quoc', nk, J(xk.rename('x'), cnx.rename('c')), '2011Q1', '2026Q3', ['x'], dv, 'như E1, trừ nhịp xuất khẩu của Trung Quốc sang nơi khác', nw=4)
else: print('không có xuất khẩu Trung Quốc trong DOT đã tải:', [c for c in l if c.startswith('CN.')])
for g, a, z in (('2011_2018', '2011Q1', '2018Q4'), ('2019_2026', '2019Q1', '2026Q3'), ('bo_2026', '2011Q1', '2025Q4')): ghi(f'E4_{g}', nk, xk.to_frame('x'), a, z, ['x'], dv, 'như E1, riêng giai đoạn', nw=4)
ghi('E1_noi_muc', nk, xk_noi.to_frame('x'), '2011Q1', '2026Q3', ['x'], dv, 'như E1 nhưng nối thẳng mức hai nguồn (lần chạy đầu, có lỗi nối)', nw=4)
ghi('E_huber', nk, xk.to_frame('x'), '2011Q1', '2026Q3', ['x'], dv, 'như E1, chống số lạ', huber=True)
ghi('E_quy_sau', nk, J(xk.rename('x'), F(xk, (1,))), '2011Q1', '2026Q3', ['F1'], dv, 'xuất khẩu của quý SAU: đo việc nhập linh kiện trước khi xuất', nw=4)
# E3 theo ngành, đối tác lấy từ biểu V04 (tổng các nước trong biểu, trừ Trung Quốc)
DT_N = ['Máy vi tính, sp điện tử và linh kiện', 'Điện thoại các loại và linh kiện']; MA_N = ['Vải các loại', 'Xơ, sợi dệt các loại', 'Nguyên phụ liệu dệt may, da, giầy']
DT_X = ['Máy vi tính và linh kiện', 'Điện thoại các loại và linh kiện']; MA_X = ['Hàng dệt may', 'Giầy dép các loại']
gn = lambda ds: P(yoy(Q(x[(x.nuoc == TQ) & x.mat_hang.isin(ds)].groupby('ky').nghin_usd.sum()))); gx = lambda ds: P(yoy(Q(o[(o.nuoc != TQ) & o.mat_hang.isin(ds)].groupby('ky').nghin_usd.sum())))
def lien(v):  # bỏ quý mà năm trước không có số (2019 trống)
    return v[v.index >= '2021Q1']
for a, na, da in (('dien_tu', DT_N, DT_X), ('may_giay', MA_N, MA_X)):
    ghi(f'E3_{a}', lien(gn(na)), lien(gx(da)).to_frame('x'), '2021Q1', '2026Q3', ['x'], '% nhập đầu vào của ngành / +1% xuất của ngành', 'theo quý, so cùng quý năm trước', nw=4)
ghi('E3_cheo_nhap_dt_xuat_may', lien(gn(DT_N)), lien(gx(MA_X)).to_frame('x'), '2021Q1', '2026Q3', ['x'], '%', 'ghép chéo; phải yếu hơn', nw=4)
ghi('E3_cheo_nhap_may_xuat_dt', lien(gn(MA_N)), lien(gx(DT_X)).to_frame('x'), '2021Q1', '2026Q3', ['x'], '%', 'ghép chéo; phải yếu hơn', nw=4)
# ---- F
HA = ['Xơ, sợi dệt các loại', 'Sắt thép các loại', 'Kim loại thường khác', 'Giấy các loại', 'Chất dẻo nguyên liệu', 'Cao su', 'Phân bón các loại']
h = x[x.mat_hang.isin(HA) & (x.luong > 0) & (x.nghin_usd > 0)].copy(); h['q'] = pd.PeriodIndex(h.ky, freq='M').asfreq('Q'); h['tq'] = h.nuoc.eq(TQ)
g = h.groupby(['mat_hang', 'q', 'tq'])[['luong', 'nghin_usd']].sum().unstack('tq').dropna()
R = pd.DataFrame({'lq': np.log(g.luong[True]/g.luong[False]), 'lp': np.log((g.nghin_usd[True]/g.luong[True])/(g.nghin_usd[False]/g.luong[False])), 'gia_tq': g.nghin_usd[True]/g.luong[True]*1000})
R = R.unstack('mat_hang'); R = R.reindex(pd.period_range(R.index.min(), R.index.max(), freq='Q')); D4 = (R-R.shift(4))*100
def bang_f(k):
    v = pd.concat({'y': D4['lq'].stack(), 'x': D4['lp'].shift(k).stack()}, axis=1).dropna(); return v
def fe(id, k, cach):
    v = bang_f(k); m = v.index.get_level_values(1); w = v-v.groupby(m).transform('mean'); q = v.index.get_level_values(0)
    r = sm.OLS(w.y, w[['x']]).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(q)[0]})
    them(id, r.params['x'], '% lượng Trung Quốc so với nơi khác / giá Trung Quốc so với nơi khác +1%', cach, f'{q.min()}–{q.max()}', len(v), ci(r.params['x'], r.bse['x'], 'gộp theo quý'), f'{q.nunique()} quý, {m.nunique()} mặt hàng')
fe('F1_gia_quy_truoc', 1, 'cách chính: giá quý trước'); fe('F2_cung_quy', 0, 'cùng quý; lệch sẵn về phía âm'); fe('F_thu_gia_quy_sau', -1, 'giá quý SAU; phải gần 0')
nw_ = l['VN.TMG_CIF_USD.W00']-l['VN.TMG_CIF_USD.CN']; pp = P(yoy(l['CN.PXP_IX'].groupby(pd.PeriodIndex(l.index, freq='M').asfreq('Q')).mean())); tuong = P(yoy(Q(l['VN.TMG_CIF_USD.CN'].dropna())))-P(yoy(Q(nw_.dropna())))
ghi('F3_chi_so_gia_xuat', tuong, pp.shift(1).to_frame('x'), '2011Q1', '2024Q4', ['x'], '% nhập từ Trung Quốc trừ nhập nơi khác / giá xuất khẩu Trung Quốc +1%', 'giá quý trước, trị giá chứ không phải lượng', nw=4)
gg = lambda ds, a, b, c: x[(x.nuoc == TQ) & (x.mat_hang == ds) & (x.ky >= a) & (x.ky <= b)][c].sum()
for ds, ten in zip(HA, ['soi', 'thep', 'kim_loai', 'giay', 'chat_deo', 'cao_su', 'phan_bon']):
    v = lambda y: gg(ds, f'{y}-01', f'{y}-09', 'nghin_usd')/gg(ds, f'{y}-01', f'{y}-09', 'luong')*1000
    q = lambda y: gg(ds, f'{y}-01', f'{y}-09', 'luong')
    for y in (2025, 2026): them(f'gia_{ten}_9t{y}', 100*(v(y)/v(y-1)-1), '%', f'giá bình quân một tấn {ds.lower()} từ Trung Quốc, 9 tháng {y} so với cùng kỳ', None, 9); them(f'luong_{ten}_9t{y}', 100*(q(y)/q(y-1)-1), '%', f'số tấn {ds.lower()} từ Trung Quốc, 9 tháng {y} so với cùng kỳ', None, 9)
# ---- G
def ty(ds, a, b):
    v = h[(h.mat_hang == ds) & (h.ky >= a) & (h.ky <= b)].groupby('tq').luong.sum(); return np.log(v[True]/v[False])
SS = ['Giấy các loại', 'Chất dẻo nguyên liệu', 'Xơ, sợi dệt các loại', 'Kim loại thường khác']
def did(id, a, b, c, d, cach):
    e = {k: 100*(ty(k, c, d)-ty(k, a, b)) for k in ['Sắt thép các loại']+SS}; v = e['Sắt thép các loại']-np.mean([e[k] for k in SS]); them(id, v, 'điểm log (x100), lượng Trung Quốc / nơi khác', cach, f'{a}–{b} so với {c}–{d}', 5, None, '; '.join(f'{k}: {q:.0f}' for k, q in e.items()))
did('G1_chinh', '2024-03', '2025-02', '2025-08', '2026-09', 'thép trừ trung bình bốn mặt hàng kia')
did('G_thu_doi_mot_nam', '2023-03', '2024-02', '2024-08', '2025-02', 'dời về trước một năm, cắt trước ngày có thuế; phải gần 0')
for a, b, i in (('2024-03', '2025-02', 'truoc'), ('2025-08', '2026-09', 'sau')):
    v = h[(h.mat_hang == 'Sắt thép các loại') & (h.ky >= a) & (h.ky <= b)]; them(f'G_phan_thep_tq_{i}', 100*v[v.tq].luong.sum()/v.luong.sum(), '% số tấn thép nhập từ các nước trong biểu', 'phần từ Trung Quốc', f'{a}–{b}', v.ky.nunique()); them(f'G_tan_thep_tq_{i}', v[v.tq].luong.sum()/v.ky.nunique()/1e3, 'nghìn tấn một tháng', 'thép từ Trung Quốc', f'{a}–{b}', v.ky.nunique())
# ---- H
TD = ['Ô tô nguyên chiếc các loại', 'Hàng điện gia dụng và linh kiện', 'Hàng rau quả', 'Hàng thuỷ sản', 'Chất thơm, mỹ phẩm và chế phẩm vệ sinh', 'Bánh kẹo và các sản phẩm từ ngũ cốc', 'Chế phẩm thực phẩm khác', 'Dược phẩm']
LL = ['Sản phẩm từ chất dẻo', 'Sản phẩm từ giấy', 'Sản phẩm từ cao su', 'Gỗ và sản phẩm gỗ', 'Sản phẩm từ kim loại thường khác', 'Thủy tinh và các sản phẩm từ thủy tinh', 'Đá quý, kim loại quý và sản phẩm', 'Phương tiện vận tảI khác và phụ tùng', 'Máy ảnh, máy quay phim và linh kiện']
c = x[x.nuoc == TQ]; M = lambda y, ds, z=9: c[(c.nam == y) & (c.thang <= z) & c.mat_hang.isin(ds)].nghin_usd.sum()/1e6
for y, z in ((2024, 12), (2025, 12), (2025, 9), (2026, 9)):
    k = f'{y}' if z == 12 else f'9t{y}'; tg = M(y, ['TONG'], z); td, ll = M(y, TD, z), M(y, LL, z); ds = c[(c.nam == y) & (c.thang <= z) & (c.mat_hang != 'TONG')].nghin_usd.sum()/1e6
    them(f'H_tong_{k}', tg, 'tỷ USD', 'nhập từ Trung Quốc', k, z); them(f'H_tieu_dung_{k}', 100*td/tg, '% tổng nhập từ Trung Quốc', 'nhóm tiêu dùng rõ ràng theo tên: '+', '.join(TD), k, z); them(f'H_lan_lon_{k}', 100*ll/tg, '%', 'nhóm lẫn lộn: '+', '.join(LL), k, z); them(f'H_dau_vao_{k}', 100*(ds-td-ll)/tg, '%', 'các mặt hàng còn lại có tên: linh kiện, nguyên liệu, máy, nhiên liệu', k, z); them(f'H_khong_ten_{k}', 100*(tg-ds)/tg, '%', 'không ghi tên mặt hàng', k, z); them(f'H_tieu_dung_usd_{k}', td, 'tỷ USD', 'nhóm tiêu dùng rõ ràng', k, z)
tg5, tg6 = M(2025, ['TONG']), M(2026, ['TONG']); them('H_tang_9t2026', 100*(tg6/tg5-1), '%', 'nhập từ Trung Quốc 9 tháng 2026 so với cùng kỳ', None, 9)
for i, ds in dict(may_tinh=DT_N[:1], dien_thoai=DT_N[1:], may_moc=['Máy móc, thiết bị, dụng cụ, phụ tùng khác'], det_may=MA_N, thep=['Sắt thép các loại'], mi_pham=TD[4:5], rau_qua=TD[2:3], o_to=TD[:1], gia_dung=TD[1:2], sp_nhua=LL[:1]).items():
    a, b = M(2025, ds), M(2026, ds); them(f'H_{i}_9t2026', b, 'tỷ USD', ' + '.join(ds), '1–9/2026', 9); them(f'H_{i}_tang', 100*(b/a-1), '%', '9 tháng 2026 so với cùng kỳ: '+' + '.join(ds), None, 9); them(f'H_{i}_gop', 100*(b-a)/(tg6-tg5), '% của phần tăng thêm', 'phần góp vào mức tăng 9 tháng 2026', None, 9)
them('H_tieu_dung_gop', 100*(M(2026, TD)-M(2025, TD))/(tg6-tg5), '% của phần tăng thêm', 'nhóm tiêu dùng rõ ràng góp vào mức tăng 9 tháng 2026', None, 9)
# phần đi Mỹ: ước theo tỷ lệ
v1 = pd.read_excel(K/'xuatkhau/tai/V01-2026.xls', header=None); T = {str(r[0]).strip(): pd.to_numeric(r[len(r)-1], errors='coerce') for r in v1.values.tolist()}; my = o[(o.nam == 2026) & (o.nuoc == 'Mỹ')].groupby('mat_hang').nghin_usd.sum()
pt = {'dien_tu': (T['Máy vi tính, sản phẩm điện tử & linh liện']+T['Điện thoại các loại và linh kiện'], my[DT_X].sum(), M(2026, DT_N)), 'may_giay': (T['Hàng dệt may']+T['Giày dép các loại'], my[MA_X].sum(), M(2026, MA_N))}
for k, (a, b, m) in pt.items(): them(f'H_ty_le_ban_my_{k}', 100*b/a, '% xuất khẩu của ngành', 'bán sang Mỹ, 9 tháng 2026', None, 9); them(f'H_dau_vao_di_my_{k}', m*b/a, 'tỷ USD', 'hàng đầu vào từ Trung Quốc nhân tỷ lệ bán sang Mỹ; giả định dùng như nhau cho mọi thị trường và không bán trong nước', None, 9)
them('H_dau_vao_di_my_phan', 100*sum(m*b/a for a, b, m in pt.values())/tg6, '% nhập từ Trung Quốc', 'cộng hai ngành trên; ước theo tỷ lệ', None, 9)
wn = {}
for y in (2025, 2026):
    d = pd.read_excel(K/f'xuatkhau/tai/V02-{y}.xls', header=None); v = pd.to_numeric(d.iloc[5, 1:], errors='coerce'); wn[y] = sum(v[v > 1e7].tolist()[:9])/1e6
    them(f'H_tong_nhap_ca_nuoc_9t{y}', wn[y], 'tỷ USD', 'tổng nhập khẩu, biểu V02', None, 9); them(f'H_phan_trung_quoc_9t{y}', 100*M(y, ['TONG'])/wn[y], '% tổng nhập khẩu', 'phần từ Trung Quốc', None, 9)
them('H_muoi_mot_thang_phan', 100*240.05/572.49, '% tổng nhập khẩu', '240,05 / 572,49 tỷ USD, thông cáo Cục Thống kê', '1–11/2026', 1); them('H_shopee_so_voi_nhap', None, '', 'không tính: khác đơn vị và khác cách đo')
SO[-1]['gia_tri'] = 0.0; SO.pop()
# ---- làm thêm sau khi đã thấy kết quả ở trên; không dùng để nâng bậc
GC = 'làm thêm sau khi đã thấy kết quả chính'
did('G2_truoc_dieu_tra', '2023-07', '2024-06', '2025-08', '2026-09', 'như G1, mốc trước là 12 tháng trước khi mở điều tra (7/2024), để tránh phần nhập dồn chờ thuế'); SO[-1]['ghi_chu'] = GC+'; '+SO[-1]['ghi_chu']
v1b = pd.read_excel(K/'xuatkhau/tai/V01-2025.xls', header=None)
def xk9(tu):
    r25 = next(r for r in v1b.values.tolist() if tu in str(r[0])); a = [pd.to_numeric(q, errors='coerce') for q in r25[1:]]; a = [q for q in a if q == q and q > 1000][:9]
    r26 = next(r for r in v1.values.tolist() if tu in str(r[0])); return sum(a)/1e6, pd.to_numeric(r26[-1], errors='coerce')/1e6
for i, tu in (('may_tinh', 'Máy vi tính'), ('dien_thoai', 'Điện thoại các loại'), ('det_may', 'Hàng dệt may')):
    a, b = xk9(tu); them(f'X_{i}_9t2026', b, 'tỷ USD', f'xuất khẩu {tu} cả nước', '1–9/2026', 9, None, GC); them(f'X_{i}_tang', 100*(b/a-1), '%', f'xuất khẩu {tu}, 9 tháng 2026 so với cùng kỳ ({a:.1f} tỷ USD)', None, 9, None, GC)
them('X_tong_tang_9t2026', 100*(XK['2026-01':'2026-09'].sum()/XK['2025-01':'2025-09'].sum()-1), '%', 'tổng xuất khẩu cả nước', None, 9, None, GC)
nn = pd.read_csv(B/'du-lieu/ty_gia_ngay.csv', index_col='ngay'); them('cny_ngay_moi', nn.cny.dropna().iloc[-1], 'nhân dân tệ / 1 USD', 'Fed H.10', nn.cny.dropna().index[-1], 1, None, GC)
them('cny_t8_2025', t.cny['2025-08'], 'nhân dân tệ / 1 USD', 'bình quân tháng', '2025-08', 1, None, GC); them('cny_t11_2026', t.cny['2026-11'], 'nhân dân tệ / 1 USD', 'bình quân tháng', '2026-11', 1, None, GC)
them('D5_te_yeu_5', 5*next(q['gia_tri'] for q in SO if q['id'] == 'D2_chinh'), '% USD/VND', 'nhân D2 với 5: tệ yếu thêm 5% thì đồng yếu thêm chừng này', None, None, None, GC)
P2 = pd.concat([cny, vnd], axis=1, keys=['c', 'v']); them('D6_12_thang_2025_cung_huong', (np.sign(P2['2025-01':'2025-12'].c) == np.sign(P2['2025-01':'2025-12'].v)).sum(), 'tháng trên 12', 'tháng 2025 mà USD/CNY và USD/VND đi cùng hướng', '2025', 12, None, GC)
json.dump({'phuong_phap_sha256': hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), 'so': SO}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
import sys
for q in SO:
    if q['id'][:2] in ('G1','G2','X_','cn','D5','D6') or '-a' in sys.argv: print(q['id'], q['gia_tri'], (q['khong_chac'] or {}).get('thap'), (q['khong_chac'] or {}).get('cao'), q['n'], q.get('ghi_chu', '') or '')
