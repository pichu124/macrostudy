"""Mọi phép tính của thẻ 6. Ghi ket-qua.json. Chạy sau 1_gom_so.py."""
import json, hashlib
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
B = Path(__file__).resolve().parent.parent
t = pd.read_csv(B/'du-lieu/thang.csv', index_col='ky').drop(columns=['nguon', 'dia_chi'])
P = pd.PeriodIndex(t.index, freq='M'); assert (P[1:] - P[:-1]).map(lambda x: x.n).unique().tolist() == [1]
dl = lambda s, k=1: 100*np.log(s).diff(k)
SO = []
def them(id, v, dv, cach, ky=None, n=None, kc=None, gc=None, kn=False):
    SO.append({'id': id, 'gia_tri': None if v is None else round(float(v), 4), 'don_vi': dv, 'cach': cach, 'ky': ky, 'n': n, 'khong_chac': kc, 'dung_ket_noi': kn, **({'ghi_chu': gc} if gc else {})})
def ci(b, se, k='95%, Newey-West'): return {'thap': round(float(b-1.96*se), 4), 'cao': round(float(b+1.96*se), 4), 'kieu': k}
def tongtre(y, x, K, tu, den, nw=6, them_x=None, huber=False):
    """y theo x(t..t-K); trả tổng hệ số x, sai số, b0, mô hình."""
    X = pd.concat({f'L{k}': x.shift(k) for k in range(K+1)}, axis=1)
    if them_x is not None: X = pd.concat([X, them_x], axis=1)
    D = pd.concat([y.rename('y'), X], axis=1).loc[tu:den].dropna(); Z = sm.add_constant(D.drop(columns='y'))
    r = sm.RLM(D.y, Z).fit() if huber else sm.OLS(D.y, Z).fit(cov_type='HAC', cov_kwds={'maxlags': nw})
    c = np.array([1. if q.startswith('L') else 0. for q in Z.columns]); V = np.asarray(r.cov_params())
    return float(c @ r.params.values), float(np.sqrt(c @ V @ c)), r, D
DV = '% USD/VND / +1% USD thế giới'
vnd, usd, giau = dl(t.vnd), dl(t.usd_rong), dl(t.usd_nuoc_giau)
A, Z = '2016-01', '2026-11'
def ghi1(id, y, x, K, tu, den, cach, **kw):
    b, s, r, D = tongtre(y, x, K, tu, den, **kw)
    them(id, b, DV, cach, f'{D.index[0]}–{D.index[-1]}', len(D), ci(b, s, '95%, Huber' if kw.get('huber') else '95%, Newey-West')); return b, s, r, D
b, s, r, D = ghi1('1A_chinh', vnd, usd, 3, A, Z, 'Tổng 4 tháng (tháng này và 3 tháng sau)')
them('1A_b0', r.params['L0'], DV, 'riêng trong cùng tháng, từ 1A', None, len(D), ci(r.params['L0'], r.bse['L0']))
for k in (1, 2, 3): them(f'1A_b{k}', r.params[f'L{k}'], DV, f'sau {k} tháng, từ 1A', None, len(D), ci(r.params[f'L{k}'], r.bse[f'L{k}']))
them('1A_R2', r.rsquared, 'tỷ lệ', 'phần biến động tháng của VND giải thích được', None, len(D))
ghi1('1B_usd_nuoc_giau', vnd, giau, 3, A, Z, 'như 1A, USD đo với các nước giàu, không có VND trong rổ')
ghi1('1C_chi_so_cuc_thong_ke', 100*np.log(1+t.vnd_nso_mom/100), usd, 3, A, Z, 'như 1A, VND theo chỉ số giá USD của Cục Thống kê')
ghi1('1D_12_thang', dl(t.vnd, 12), dl(t.usd_rong, 12), 0, A, Z, 'thay đổi 12 tháng theo thay đổi 12 tháng', nw=12)
ghi1('1E_7_thang', vnd, usd, 6, A, Z, 'như 1A, cộng tới 6 tháng sau')
ghi1('1F_huber', vnd, usd, 3, A, Z, 'như 1A, chống số lạ', huber=True)
for n, a, z in (('2007_2015', '2007-01', '2015-12'), ('2016_2021', '2016-01', '2021-12'), ('2022_2026', '2022-01', Z), ('2022_2025', '2022-01', '2025-12')):
    q = ghi1(f'1A_{n}', vnd, usd, 3, a, z, 'như 1A, từng giai đoạn'); them(f'1A_{n}_R2', q[2].rsquared, 'tỷ lệ', 'R2', None, len(q[3]))
    ghi1(f'1B_{n}', vnd, giau, 3, a, z, 'như 1B, từng giai đoạn')
    y = vnd.loc[a:z]; them(f'dung_yen_{n}', 100*(y.abs() < .1).mean(), '% số tháng', 'tháng USD/VND đổi dưới 0,1%', f'{a}–{z}', len(y)); them(f'do_lech_{n}', y.std(), '%/tháng', 'độ lệch chuẩn thay đổi tháng', f'{a}–{z}', len(y))
y = vnd.loc[A:Z]; them('do_lech_vnd', y.std(), '%/tháng', 'độ lệch chuẩn thay đổi tháng', f'{A}–{Z}', len(y)); them('dung_yen_vnd', 100*(y.abs() < .1).mean(), '% số tháng', 'dưới 0,1%', f'{A}–{Z}', len(y))
TEN = {'thb': 'baht Thái', 'myr': 'ringgit Malaysia', 'sgd': 'đô la Singapore', 'krw': 'won Hàn', 'twd': 'đô la Đài Loan', 'inr': 'rupee Ấn', 'cny': 'nhân dân tệ', 'hkd': 'đô la Hồng Kông (neo cứng)'}
bn, sd = {}, {}
for c in TEN:
    q = ghi1(f'nuoc_{c}', dl(t[c]), usd, 3, A, Z, f'như 1A, {TEN[c]}'); bn[c] = q[0]; sd[c] = dl(t[c]).loc[A:Z].std(); them(f'do_lech_{c}', sd[c], '%/tháng', f'độ lệch chuẩn, {TEN[c]}', f'{A}–{Z}', 131)
k7 = [c for c in TEN if c != 'hkd']; them('nuoc_trung_vi_7', np.median([bn[c] for c in k7]), DV, 'trung vị 7 đồng tiền châu Á, không kể Hồng Kông', f'{A}–{Z}', 7); them('do_lech_trung_vi_7', np.median([sd[c] for c in k7]), '%/tháng', 'trung vị 7 đồng tiền', f'{A}–{Z}', 7)
# 1G sức ép
dt = dl(t.du_tru_trieu_usd)
ghi1('1G_suc_ep', vnd-dt, usd, 3, A, '2025-05', 'ΔVND trừ % đổi dự trữ, theo USD; không dùng cho mức độ')
ghi1('1G_du_tru', dt, usd, 3, A, '2025-05', '% đổi dự trữ ngoại hối theo USD (đơn vị: % dự trữ / +1% USD)')
ghi1('1G_du_tru_2022_2025', dt, usd, 3, '2022-01', '2025-05', '% đổi dự trữ ngoại hối theo USD (đơn vị: % dự trữ / +1% USD)')
# phép thử số 1
F = pd.concat({f'F{k}': usd.shift(-k) for k in (1, 2, 3)}, axis=1)
_, _, r, D = tongtre(vnd, usd, 3, A, Z, them_x=F); c = np.array([1. if q.startswith('F') else 0. for q in r.params.index]); bb = c@r.params.values; ss = np.sqrt(c@np.asarray(r.cov_params())@c)
from scipy import stats
them('thu_usd_thang_sau', bb, DV, 'USD của 1–3 tháng SAU, thêm vào 1A; phải gần 0', f'{D.index[0]}–{D.index[-1]}', len(D), ci(bb, ss), f'p = {2*stats.norm.sf(abs(bb/ss)):.3f}')
# dịch vòng
y, x = vnd.loc[A:Z], usd.loc['2015-10':Z]; n = len(y); that = tongtre(vnd, usd, 3, A, Z)[0]; g = []
xv = usd.loc[A:Z].values
for k in range(12, n-12):
    xs = pd.Series(np.roll(xv, k), y.index); g.append(tongtre(y, xs, 3, A, Z)[0])
them('thu_dich_vong', np.median(g), DV, 'dịch vòng USD 12 tới n-12 tháng; trung vị phải gần 0', f'{A}–{Z}', len(g), {'thap': round(np.quantile(g, .025), 4), 'cao': round(np.quantile(g, .975), 4), 'kieu': '95% các số dịch vòng'}, f'hệ số thật {that:.3f}; tỷ lệ số dịch vòng có trị tuyệt đối lớn hơn: {np.mean(np.abs(g) >= abs(that)):.3f}')
# Quan hệ 2
t['cl'] = t.ls_my_3m - t.ls_gui_vn; D2 = '% USD/VND / +1 điểm chênh lệch lãi suất Mỹ trừ Việt Nam'
def q2(id, y, h, tu, den, cach, co_usd=True, nw=6):
    d = pd.DataFrame({'y': dl(y, h).shift(-h), 'cl': t.cl, 'usd': dl(t.usd_rong, h).shift(-h)}).loc[tu:den].dropna(); X = d[['cl', 'usd']] if co_usd else d[['cl']]
    r = sm.OLS(d.y, sm.add_constant(X)).fit(cov_type='HAC', cov_kwds={'maxlags': nw}); them(id, r.params['cl'], D2, cach, f'{d.index[0]}–{d.index[-1]}', len(d), ci(r.params['cl'], r.bse['cl'])); return r
q2('2A_chinh', t.vnd, 3, A, '2023-12', 'mức chênh lệch hôm nay, đổi USD/VND 3 tháng sau, trừ phần USD thế giới')
q2('2A_2007_2023', t.vnd, 3, '2007-01', '2023-12', 'như 2A, mẫu dài')
q2('2A_khong_tru_usd', t.vnd, 3, A, '2023-12', 'như 2A, không trừ USD thế giới', False)
q2('2C_12_thang', t.vnd, 12, A, '2023-12', 'như 2A, 12 tháng sau', nw=12)
q2('2C_2007_2023', t.vnd, 12, '2007-01', '2023-12', 'như 2A, 12 tháng sau, mẫu dài', nw=12)
UL = pd.concat({f'U{k}': usd.shift(k) for k in range(4)}, axis=1)
for id, a in (('2B_doi_chenh_lech', A), ('2B_2007_2023', '2007-01')):
    b, s, r, D = tongtre(vnd, t.cl.diff(), 3, a, '2023-12', them_x=UL); them(id, b, D2, 'thay đổi chênh lệch, tổng 4 tháng, trừ USD thế giới', f'{D.index[0]}–{D.index[-1]}', len(D), ci(b, s))
q2('thu_baht', t.thb, 3, A, '2023-12', 'như 2A nhưng đoán đồng baht Thái; phải gần 0')
for a in ('2021-12', '2022-12', '2023-12'): them(f'chenh_lech_{a}', t.cl[a], 'điểm %', 'lãi suất 3 tháng Mỹ trừ lãi suất gửi Việt Nam (IMF)', a, 1)
# ngoài mẫu và từng năm
_, _, r, _ = tongtre(vnd, usd, 3, '2016-01', '2021-12'); X = sm.add_constant(pd.concat({f'L{k}': usd.shift(k) for k in range(4)}, axis=1)); doan = X.dropna()@r.params
for nam in range(2016, 2027):
    z = f'{nam}-12' if nam < 2026 else '2026-11'
    a = f'{nam-1}-12'; pc = lambda c: 100*(t[c][z]/t[c][a]-1); ky = f'{a}–{z}'
    them(f'nam_{nam}_vnd', pc('vnd'), '%', 'bình quân tháng cuối so với tháng 12 năm trước', ky, 1); them(f'nam_{nam}_usd', pc('usd_rong'), '%', 'USD rộng, cùng kỳ', ky, 1)
    if nam >= 2022: them(f'nam_{nam}_doan', 100*(np.exp(doan.loc[f'{nam}-01':z].sum()/100)-1), '%', 'đoán bằng 1A ước trên 2016–2021', ky, 1)
for id, a, z in (('dot_2022_2_10', '2022-02', '2022-10'), ('dot_2022_10_12', '2022-10', '2022-12'), ('dot_2022_10_2023_1', '2022-10', '2023-01'), ('dot_2024_12_4', '2023-12', '2024-04'), ('dot_2024_9_12', '2024-09', '2024-12'), ('dot_2025_12_8', '2024-12', '2025-08'), ('dot_2026_7_11', '2026-07', '2026-11'), ('muoi_nam_2016_2026', '2016-11', '2026-11'), ('dot_2011_2_thang', '2011-01', '2011-02')):
    for c, m in (('vnd', 'vnd'), ('usd_rong', 'usd')): them(f'{id}_{m}', 100*(t[c][z]/t[c][a]-1), '%', 'bình quân tháng', f'{a}–{z}', 1)
R = t.du_tru_trieu_usd/1000
for a in ('2015-12', '2021-12', '2022-02', '2022-12', '2023-12', '2024-12', '2025-05'): them(f'du_tru_{a}', R[a], 'tỷ USD', 'IMF, cuối tháng', a, 1)
them('du_tru_giam_2022', 100*(R['2022-12']/R['2021-12']-1), '%', 'cuối 2022 so với cuối 2021', '2021-12–2022-12', 1)
NK = 572.49/11; them('nhap_khau_thang_2026', NK, 'tỷ USD/tháng', 'Cục Thống kê, 11 tháng 2026 chia 11', '2026-01–2026-11', 11)
NK11 = 61.08
for id, v, kn, gc in (('thang_nk_836', 83.6, False, 'dự trữ cuối 2025 theo Bộ Tài chính Mỹ'), ('thang_nk_876', 87.6, False, 'dự trữ 18/6/2026, mới thấy ở tóm tắt'), ('thang_nk_827', 82.7, True, 'dự trữ 8/2026 qua Finhay')): them(id, v/NK, 'tháng nhập khẩu', 'dự trữ chia nhập khẩu bình quân tháng 11 tháng 2026', '2026', 1, None, gc, kn)
them('thang_nk_836_thang11', 83.6/NK11, 'tháng nhập khẩu', 'như trên, chia nhập khẩu riêng tháng 11/2026', '2026', 1)
# chênh lệch tự do và ngân hàng
q = pd.read_csv(B/'du-lieu/tu_do_ngan_hang.csv')
for _, w in q.iterrows():
    if w.tu_do_ban > 0 and w.ngan_hang_ban > 0: them(f'tu_do_{w.ngay}', 100*(w.tu_do_ban/w.ngan_hang_ban-1), '%', 'giá bán USD tự do so với giá bán của ngân hàng', w.ngay, 1)
json.dump({'phuong_phap_sha256': hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), 'so': SO}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for x in SO: print(x['id'], x['gia_tri'], x['n'], x['khong_chac'] and (x['khong_chac']['thap'], x['khong_chac']['cao']), x.get('ghi_chu', ''))
