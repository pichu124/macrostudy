"""Thẻ 3: giá xăng dầu bán lẻ tới CPI, và năm 2026."""
from the2b import *
from lunardate import LunarDate

cpi = doc('cpi_viet_nam').set_index('ky'); nhom = doc('cpi_viet_nam_nhom').pivot(index='ky', columns='nhom', values='mom_pct')
nl = doc('nhien_lieu_cpi_thang').set_index('ky'); TH = [k for k in cpi.index if k >= '2015-06']
qs = doc('quyen_so_ro_cpi')
def w_cu(ky):                                                       # quyền số xăng dầu tự tính của hai rổ cũ
    return 4.19 if ky <= '2020-07' else 3.59
W_XD = [float(qs[(qs.nhom == 'Xăng dầu') & qs.giai_doan.str.startswith(p)].quyen_so_pct.iloc[0]) for p in ('2015-2020', '2020-2025')]
assert W_XD == [4.19, 3.59]
W_GT = {'cu1': 9.37, 'cu2': 9.67, 'moi': 9.98}
def w_gt(ky): return 9.37 if ky <= '2020-07' else 9.67 if ky <= '2025-10' else 9.98
for a, b in (('2015-2020', 9.37), ('2020-2025', 9.67), ('2025-2030', 9.98)): assert abs(float(qs[(qs.nhom == 'Giao thông') & qs.giai_doan.str.startswith(a) & qs.cach_co_so.str.startswith('Cục')].quyen_so_pct.iloc[0]) - b) < 1e-9
_bc = {e['id']: e for e in json.load(open(GOC + 'bang-chung.json'))}
W_BAO = 4.53; assert '4,53%' in _bc['c03']['trich_nguyen_van'] and '0,36 điểm' in _bc['c01']['trich_nguyen_van']

# ---------- mùa vụ, Tết ----------
def tet(nam):
    t = LunarDate(nam, 1, 1).to_solar_date() if hasattr(LunarDate(nam, 1, 1), 'to_solar_date') else LunarDate(nam, 1, 1).toSolarDate(); return pd.Timestamp(t)
TET = {n: tet(n) for n in range(2015, 2028)}
def phan_tet(ky):
    r = 0
    for t in TET.values(): r += sum((t + pd.Timedelta(days=i)).strftime('%Y-%m') == ky for i in range(-7, 8)) / 15
    return r
Z = pd.DataFrame({f'm{m}': [1. * (int(k[5:]) == m) for k in TH] for m in range(1, 13)}, index=TH); Z['tet'] = [phan_tet(k) for k in TH]

# ---------- chuỗi xăng dầu F ----------
gt = doc('gia_ban_le_thang').set_index('ky'); du = lambda c, t: gt[c].where(gt[t] >= .7)
Gx = 100 * (gt.xang95_noi_bq_dl.where(gt.xang95_noi_ty_le_thoi_gian_biet >= .7).pct_change(fill_method=None)); Dx = 100 * (gt.diesel_bq_dl.where(gt.diesel_ty_le_thoi_gian_biet >= .7).pct_change(fill_method=None))
_c = pd.DataFrame(dict(F=nl.nhien_lieu_mom_pct.where(nl.cach_co_so == 'neu_thang'), G=Gx, D=Dx)).dropna(); _m = sm.OLS(_c.F, _c[['G', 'D']]).fit(); A_TRAN, B_TRAN = _m.params['G'], _m.params['D']   # giá trần -> xăng dầu
_c3 = pd.DataFrame(dict(F=nl.nhien_lieu_mom_pct, G=nl.xang_mom_pct, D=nl.dau_diesel_mom_pct)).dropna(); _m3 = sm.OLS(_c3.F, _c3[['G', 'D']]).fit(); A, BB = _m3.params['G'], _m3.params['D']   # đúng câu đã ghi: tháng có đủ ba số của Cục Thống kê
F_tran = (A_TRAN * Gx + B_TRAN * Dx).reindex(TH); F_nl = nl.nhien_lieu_mom_pct.reindex(TH)
F_nso2 = (A * nl.xang_mom_pct + BB * nl.dau_diesel_mom_pct).reindex(TH)
F_dg = (nl.nhien_lieu_dong_gop_diem_pct / pd.Series({k: w_cu(k) / 100 for k in nl.index})).reindex(TH)
F = F_nl.fillna(F_nso2).fillna(F_tran)                              # CHUỖI CHÍNH, đúng phuong-phap.md mục 6
_suy = F_nl.where(nl.cach_co_so.reindex(TH).eq('neu_thang') | nl.dau_diesel_mom_pct.reindex(TH).isna())
F_nham = _suy.fillna((A_TRAN * nl.xang_mom_pct + B_TRAN * nl.dau_diesel_mom_pct).reindex(TH)).fillna(F_tran)   # bản mã đầu tiên, dùng nhầm tỷ lệ của giá trần
YOY = nl.nhien_lieu_yoy_neu_pct.copy(); YOY['2026-01'], YOY['2026-02'] = -9.62, -8.38                          # c21, kiểm chữ ở kiem_F
FYOY = F.copy()                                                     # ngoài kế hoạch: 2–11/2026 suy từ số so cùng kỳ Cục Thống kê nêu
for _a, _b in zip(TH[TH.index('2026-01'):], TH[TH.index('2026-02'):]): FYOY[_b] = 100 * ((1 + YOY[_b] / 100) / (1 + YOY[_a] / 100) * (1 + F[f'2025{_b[4:]}'] / 100) - 1)
_z = pd.DataFrame(dict(F=FYOY, G=nl.xang_mom_pct.reindex(TH), D=nl.dau_diesel_mom_pct.reindex(TH))).loc['2026-02':'2026-11']; _mm = sm.OLS(_z.F, _z[['G', 'D']]).fit(); A_MOI, B_MOI = _mm.params['G'], _mm.params['D']
F15 = F.fillna(F_dg)                                                # bản dài từ 10/2015, tháng thiếu suy từ điểm đóng góp
NGUON_F = pd.Series(np.where(F_nl.notna(), 'nso_xang_dau', np.where(F_nso2.notna(), 'nso_xang+diesel', np.where(F_tran.notna(), 'gia_tran', np.where(F_dg.notna(), 'nso_diem_dong_gop', 'thieu')))), index=TH)
C = cpi.cpi_mom_pct.reindex(TH)

def kiem_F():
    ghi('4_F_ghep_gia_tran', A_TRAN, '% xăng dầu / % xăng', 'ghép xăng dầu từ xăng và diesel (giá trần), khớp số Cục Thống kê nêu', '6/2018–7/2023', _m.nobs, *_m.conf_int().loc['G'], 'khoảng 95%', 3, 'chuoi_F', he_so_diesel=B_TRAN, R2=_m.rsquared, sai_so=np.sqrt(_m.ssr / _m.df_resid), ghi_chu='Tổng hai hệ số dưới 1 vì nhóm xăng dầu có cả dầu nhờn và thứ khác ít đổi giá.')
    for ten, m_, a_, b_, kk in (('nso', _m3, A, BB, '11/2021–7/2026'), ('ro_moi', _mm, A_MOI, B_MOI, '2–11/2026')): ghi(f'4_F_ghep_{ten}', a_, '% xăng dầu / % xăng', 'ghép xăng dầu từ xăng và diesel, đều là số Cục Thống kê' + ('' if ten == 'nso' else ', riêng rổ mới'), kk, m_.nobs, *m_.conf_int().loc['G'], 'khoảng 95%', 3, 'chuoi_F', he_so_diesel=b_, R2=m_.rsquared, ghi_chu='Chỉ số nhiên liệu của Cục Thống kê gần như chỉ đi theo xăng; diesel hầu như không có phần.')
    v = nl.nhien_lieu_yoy_neu_pct
    for k in ('2025-09', '2026-01', '2026-02', '2026-03', '2026-04', '2026-05', '2026-06', '2026-07', '2026-08', '2026-09', '2026-10', '2026-11'):
        nso = v.get(k); nso = {'2026-01': -9.62, '2026-02': -8.38}.get(k, nso)
        i = TH.index(k); f = F.iloc[i - 11:i + 1]; tinh = 100 * (np.prod(1 + f / 100) - 1); ghi(f'4_F_kiem_yoy_{k}', tinh, '% so cùng kỳ', 'nhân dồn 12 tháng chuỗi F', k, 12, the=3, qh='chuoi_F', nso_neu=nso, lech=tinh - nso, ban_ma_dau=100 * (np.prod(1 + F_nham.iloc[i - 11:i + 1] / 100) - 1), loai='kiem_du_lieu')
    for q in ('9,62', '8,38'): assert q in _bc['c21']['trich_nguyen_van']

def X4(Fs, ds=range(4), them=None):
    X = pd.concat([Z, tre(Fs, ds)], axis=1); return X if them is None else pd.concat([X, them], axis=1)
def mau(ix): return f'{int(ix[0][5:])}/{ix[0][:4]}–{int(ix[-1][5:])}/{ix[-1][:4]}'    # tháng đầu và tháng cuối thật sự có trong mẫu
def ky_(X, y, tu, den, bo=None):
    o = (X.index >= tu) & (X.index <= den) & X.notna().all(axis=1) & y.notna()
    if bo is not None: o &= ~np.isin([int(k[:4]) for k in X.index], bo)
    return y[o], X[o]
def iv(y, X, noi, ZZ, L=6):
    """2SLS, sai số chuẩn Newey–West. noi: cột nội sinh; ZZ: biến công cụ thêm."""
    ngoai = X.drop(columns=noi); Q = pd.concat([ngoai, ZZ], axis=1); Xh = X.copy(); Fs = []
    for c in noi:
        m = sm.OLS(X[c], Q).fit(); Xh[c] = m.fittedvalues; R = np.zeros((ZZ.shape[1], Q.shape[1])); R[:, -ZZ.shape[1]:] = np.eye(ZZ.shape[1]); Fs.append(float(m.f_test(R).fvalue))
    b = np.linalg.lstsq(Xh.values, y.values, rcond=None)[0]; u = y.values - X.values @ b; H = Xh.values * u[:, None]; n, k = X.shape; S = H.T @ H
    for l in range(1, L + 1): G_ = H[l:].T @ H[:-l]; S += (1 - l / (L + 1)) * (G_ + G_.T)
    A_ = np.linalg.inv(Xh.values.T @ Xh.values); V = A_ @ S @ A_ * n / (n - k); w = np.isin(X.columns, noi).astype(float); return w @ b, np.sqrt(w @ V @ w), min(Fs), n

def chay_4():
    # 4A, 4B
    for t, w, kk, nn in (('2015_2020', 4.19, '2015–7/2020', 15), ('2020_2025', 3.59, '8/2020–10/2025', 8)):
        q = qs[(qs.nhom == 'Xăng dầu') & qs.giai_doan.str.startswith(t[:4])].iloc[0]; ghi(f'4A_{t}', w / 10, 'điểm % CPI / +10% xăng dầu, ngay trong tháng', 'quyền số (điểm đóng góp Cục Thống kê nêu chia cho % đổi)', kk, nn, float(q.nho_nhat) / 10, float(q.lon_nhat) / 10, 'nhỏ nhất và lớn nhất giữa các câu', 3, 'xang_cpi', ghi_chu='4A và 4B cùng một nguồn, chỉ tính là MỘT cách.')
    ghi('4A_ro_moi_bao', W_BAO / 10, 'điểm % CPI / +10% xăng dầu, ngay trong tháng', 'quyền số 4,53% báo dẫn (chỉ thấy tóm tắt)', 'từ 11/2025', 1, the=3, qh='xang_cpi', kieu='')
    ghi('4B_nso_036', .36, 'điểm % CPI / +10% xăng dầu, ngay trong tháng', 'câu của Cục Thống kê, đã mở nguồn', '7/2022', 1, the=3, qh='xang_cpi', kieu='')
    # 4B2: nhóm giao thông theo giá trần Bộ Công Thương
    y = nhom.giao_thong.reindex(TH)
    for t, tu, den, w in (('2018_7_2020', '2018-05', '2020-07', 9.37), ('8_2020_10_2025', '2020-08', '2025-10', 9.67), ('tu_11_2025', '2025-11', '2026-11', 9.98), ('8_2020_11_2026', '2020-08', '2026-11', None)):
        for ten, Fs in (('gia_tran', F_tran), ('F', F), ('F_yoy', FYOY)):
            o = (y.index >= tu) & (y.index <= den) & Fs.notna(); m = hac(y[o], sm.add_constant(Fs[o].rename('b0')), 3); ww = w or 9.72; q = tong(m, ['b0'])
            ghi(f'4B2_{t}_{ten}', q[0] * ww / 10, 'điểm % CPI / +10% xăng dầu, ngay trong tháng', 'nhóm giao thông theo xăng dầu (' + ('giá trần của Bộ Công Thương' if ten == 'gia_tran' else 'chuỗi ' + ten) + ') × quyền số giao thông đã công bố', f'{tu} – {den}', m.nobs, q[2] * ww / 10, q[3] * ww / 10, 'khoảng 95%', 3, 'xang_cpi', R2=m.rsquared, giao_thong_moi_1pct=q[0])
    # 4C chính
    bb = [f'b{k}' for k in range(4)]; y, X = ky_(X4(F), C, '2018-05', '2026-11'); m = hac(y, X); q = tong(m, bb); kl, kh = khoi(y, X, bb, 6)
    ghi('4C_chinh_3thang', 10 * q[0], 'điểm % CPI / +10% xăng dầu, cộng dồn 3 tháng sau', 'hồi quy tháng, mùa vụ, Tết, trễ 0–3 (cách chính)', mau(y.index), m.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', p=q[4], R2=m.rsquared, khoi_thap=10 * kl, khoi_cao=10 * kh)
    for k in range(4): c = tong(m, bb[:k + 1]); ghi(f'4C_chinh_den_thang{k}', 10 * c[0], 'điểm % CPI / +10% xăng dầu, cộng dồn', '4C', mau(y.index), m.nobs, 10 * c[2], 10 * c[3], 'khoảng 95%', 3, 'xang_cpi', p=c[4])
    M = {'chinh': m}
    y25, X25 = ky_(X4(F), C, '2018-05', '2025-12'); m25 = hac(y25, X25); M['den2025'] = m25
    # độ vững
    P_ = pd.concat([nhom.y_te, nhom.giao_duc], axis=1).reindex(TH); fA, fB = F.clip(lower=0), F.clip(upper=0)
    def th(ten, mo_ta, Fs=F, ds=range(4), tu='2018-05', den='2026-11', bo=None, them=None, yy=C, L=6):
        y, X = ky_(X4(Fs, ds, them), yy, tu, den, bo); X = X.loc[:, (X != 0).any()]; m = hac(y, X, L); c = [f'b{k}' for k in ds]; q = tong(m, c)
        ghi(f'4C_vung_{ten}', 10 * q[0], 'điểm % CPI / +10% xăng dầu, cộng dồn', '4C: ' + mo_ta, mau(y.index), m.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', p=q[4], R2=m.rsquared, ngay_trong_thang=10 * m.params['b0'], loai='do_vung'); return m
    for L in (0, 1, 6, 12): th(f'tre{L}', f'trễ 0–{L} tháng', ds=range(L + 1), L=max(6, L))
    for n in range(2018, 2027): th(f'bo{n}', f'bỏ năm {n}', bo=[n])
    th('bo2020_2022_2026', 'bỏ 2020, 2022, 2026', bo=[2020, 2022, 2026]); th('truoc_8_2020', 'trước 8/2020', F15, tu='2015-10', den='2020-07'); th('8_2020_12_2025', '8/2020–12/2025', tu='2020-08', den='2025-12'); th('tu_8_2020', 'từ 8/2020', tu='2020-08')
    # thêm 25/12/2026 sau khi soát: ghi riêng phần ngay trong tháng của kỳ 8/2020–12/2025 để thẻ dẫn thẳng được (số đã có sẵn ở trường ngay_trong_thang)
    yv, Xv = ky_(X4(F), C, '2020-08', '2025-12'); Xv = Xv.loc[:, (Xv != 0).any()]; mv = hac(yv, Xv); qv = tong(mv, ['b0']); assert abs(10 * qv[0] - gia('4C_vung_8_2020_12_2025')['ngay_trong_thang']) < 1e-4
    ghi('4C_8_2020_12_2025_thang0', 10 * qv[0], 'điểm % CPI / +10% xăng dầu, ngay trong tháng', '4C: 8/2020–12/2025, chỉ phần ngay trong tháng', '2020-08 – 2025-12', mv.nobs, 10 * qv[2], 10 * qv[3], 'khoảng 95%', 3, 'xang_cpi', p=qv[4], loai='do_vung')
    th('F_yoy', '2026 suy từ số so cùng kỳ của Cục Thống kê', FYOY); th('ban_ma_dau', 'bản mã đầu, ghép xăng dầu bằng tỷ lệ của giá trần', F_nham); th('gia_tran', 'chỉ dùng giá trần, không dùng số Cục Thống kê', F_tran); th('tu_10_2015', 'từ 10/2015, tháng thiếu suy từ điểm đóng góp', F15, tu='2015-10'); th('tu_10_2015_den_2025', 'từ 10/2015 tới 12/2025', F15, tu='2015-10', den='2025-12')
    th('them_yte_giaoduc', 'thêm nhóm y tế và giáo dục', them=P_); th('them_yte_giaoduc_anuong', 'thêm y tế, giáo dục, ăn uống', them=pd.concat([P_, nhom.an_uong.reindex(TH)], axis=1)); th('tet_tre', 'thêm Tết của tháng trước', them=Z.tet.shift(1).rename('tet1')); th('den2025_tre6', 'tới 12/2025, trễ 0–6', ds=range(7), den='2025-12'); th('den2025_tre12', 'tới 12/2025, trễ 0–12', ds=range(13), den='2025-12', L=12)
    XX = pd.concat([Z, tre(fA, range(4)).add_prefix('len_'), tre(fB, range(4)).add_prefix('xuong_')], axis=1); y_, X_ = ky_(XX, C, '2018-05', '2026-11'); ma = hac(y_, X_)
    for den, mm in (('2026-11', ma), ('2025-12', hac(*ky_(XX, C, '2018-05', '2025-12')))):
        cu, cd = [f'len_b{k}' for k in range(4)], [f'xuong_b{k}' for k in range(4)]; w = np.array([1. if q in cu else -1. if q in cd else 0. for q in mm.model.exog_names]); t = mm.t_test(w); e, s = 10 * float(np.squeeze(t.effect)), 10 * float(np.squeeze(t.sd)); sf = '' if den == '2026-11' else '_den2025'
        for a, c in (('len', cu), ('xuong', cd)): kn = mau(ky_(XX, C, '2018-05', den)[0].index); q = tong(mm, c); ghi(f'4C_{a}{sf}', 10 * q[0], 'điểm % CPI / 10% xăng dầu đổi, cộng dồn 3 tháng sau', '4C, tách xăng dầu ' + ('lên' if a == 'len' else 'xuống'), kn, mm.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', loai='do_vung')
        ghi(f'4C_len_tru_xuong{sf}', e, 'điểm %', '4C, chênh lên trừ xuống', kn, mm.nobs, e - 1.96 * s, e + 1.96 * s, 'khoảng 95%', 3, 'xang_cpi', p=float(np.squeeze(t.pvalue)), loai='do_vung')
    # 4D chiếu cục bộ
    I = np.log(1 + C / 100).cumsum() * 100; IF = np.log(1 + F / 100).cumsum() * 100
    for den in ('2026-11', '2025-12'):
        for h in (0, 1, 2, 3, 6, 9, 12):
            yy, ff = I.shift(-h) - I.shift(1), IF.shift(-h) - IF.shift(1); tt = Z.tet.rolling(h + 1).sum().shift(-h).rename('tet_h'); X = pd.concat([Z.drop(columns='tet'), tt, F.rename('b0'), tre(F, (1, 2, 3)).add_prefix('kF_'), tre(C, (1, 2, 3)).add_prefix('kC_')], axis=1)
            i_max = TH.index(den) - h; y1, X1 = ky_(X, yy, '2018-05', TH[i_max]); m1 = hac(y1, X1, 6 + h); m2 = hac(ff.reindex(X1.index), X1, 6 + h); r = m2.params['b0']; sf = '' if den == '2026-11' else '_den2025'
            ghi(f'4D_thang{h}{sf}', 10 * m1.params['b0'] / r, 'điểm % CPI / +10% xăng dầu còn giữ, cộng dồn', 'chiếu cục bộ, chia cho mức xăng dầu còn đổi sau h tháng', mau(y1.index), m1.nobs, 10 * (m1.params['b0'] - 1.96 * m1.bse['b0']) / r, 10 * (m1.params['b0'] + 1.96 * m1.bse['b0']) / r, 'khoảng 95% (coi mẫu số là chắc)', 3, 'xang_cpi', xang_con_giu=r, chua_chia=10 * m1.params['b0'])
    # 4E tháng biến động lớn
    lon = [k for k in TH if '2015-10' <= k <= '2026-11' and np.isfinite(F15[k]) and abs(F15[k]) >= 8]; r = []
    for k in lon:
        cung = [j for j in TH if j[5:] == k[5:] and j not in lon and np.isfinite(C[j]) and j >= '2015-10' and abs(Z.tet[j] - Z.tet[k]) <= .5]
        nen = np.median([C[j] for j in cung]) if len(cung) >= 3 else np.nan; v = 10 * (C[k] - nen) / F15[k]; r.append(v)
        ghi(f'4E_{k}', v, 'điểm % CPI / 10% xăng dầu đổi, ngay trong tháng', 'CPI trừ trung vị cùng tháng ở năm không biến động lớn, chia cho F', k, len(cung), the=3, qh='xang_cpi', F=F15[k], cpi=C[k], nen=nen, loai='chi_tiet')
    r = pd.Series(r, index=lon).dropna()
    for ten, z in (('tat_ca', r), ('bo2026', r[r.index < '2026']), ('len', r[[F15[k] > 0 for k in r.index]]), ('xuong', r[[F15[k] < 0 for k in r.index]])): ghi(f'4E_trung_vi_{ten}', z.median(), 'điểm % CPI / 10% xăng dầu đổi, ngay trong tháng', 'trung vị các tháng |F| ≥ 8%', '10/2015–11/2026', len(z), z.quantile(.25), z.quantile(.75), 'nửa giữa', 3, 'xang_cpi')
    # 4F biến công cụ
    tx = (chi_so_thue() * .85 + chi_so_thue('diesel') * .15).diff().mul(100).reindex(TH)
    for ng, cot in (('ecb', 'ecb_usd'), ('insee', 'insee_usd')):
        s = thang_brent(cot); b = (np.log(s * fx_t.reindex(s.index)).diff() * 100).reindex(TH); ZZ = pd.concat([tre(b, range(6)).add_prefix('d_'), tre(tx, range(4)).add_prefix('t_')], axis=1)
        for den in ('2026-10', '2025-12'):
            if den == '2025-12' and ng == 'insee': continue
            y1, X1 = ky_(X4(F), C, '2018-05', den); Z1 = ZZ.reindex(X1.index); ok = Z1.notna().all(axis=1); b1, se, F1, n = iv(y1[ok], X1[ok], bb, Z1[ok])
            ghi(f'4F_{ng}_{den}', 10 * b1, 'điểm % CPI / +10% xăng dầu, cộng dồn 3 tháng sau', 'biến công cụ: Brent trễ 0–5 và thuế trễ 0–3' + ('' if den == '2025-12' else f'; Brent sau 5/2026 theo {ng.upper()}'), mau(y1[ok].index), n, 10 * (b1 - 1.96 * se), 10 * (b1 + 1.96 * se), 'khoảng 95%', 3, 'xang_cpi', F_vong_mot_nho_nhat=F1)
    # vòng hai
    for ten, wm in (('w359', 3.59), ('w453', 4.53)):
        w = pd.Series([w_cu(k) if k <= '2025-10' else wm for k in TH], index=TH) / 100; Cx = (C - w * F) / (1 - w)
        for den in ('2026-11', '2025-12'):
            if den == '2025-12' and ten == 'w453': continue
            for L in (3, 6, 12):
                y1, X1 = ky_(X4(F, range(L + 1)), Cx, '2018-05', den); m1 = hac(y1, X1, max(6, L)); q = tong(m1, [f'b{k}' for k in range(L + 1)]); mde = 28 * q[1]; ghi(f'4V2_khong_xang_{ten}_{den}_tre{L}', 10 * q[0], 'điểm % của CPI không xăng dầu / +10% xăng dầu, cộng dồn', f'vòng hai: CPI đã bỏ xăng dầu, trễ 0–{L}', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'vong_hai', p=q[4], ngay_trong_thang=10 * m1.params['b0'], muc_nho_nhat_phat_hien=mde)
    loi = cpi.loi_mom_pct.reindex(TH)
    for ten, tu, den, Fs in (('truoc_2_2021', '2015-11', '2021-01', F15), ('2_2021_12_2025', '2021-02', '2025-12', F), ('2_2021_11_2026', '2021-02', '2026-11', F)):
        for L in (3, 6):
            y1, X1 = ky_(X4(Fs, range(L + 1)), loi, tu, den); m1 = hac(y1, X1); q = tong(m1, [f'b{k}' for k in range(L + 1)]); ghi(f'4V2_loi_{ten}_tre{L}', 10 * q[0], 'điểm % lạm phát cơ bản / +10% xăng dầu, cộng dồn', f'lạm phát cơ bản, trễ 0–{L}', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'vong_hai', p=q[4], R2=m1.rsquared, muc_nho_nhat_phat_hien=28 * q[1])
    # phép thử giả
    for den in ('2026-11', '2025-12'):
        X = X4(F); X['sau1'] = F.shift(-1); y1, X1 = ky_(X, C, '2018-05', den); m1 = hac(y1, X1); q = tong(m1, ['sau1']); s0 = tong(m1, bb)[0]; ghi(f'4_gia_F_thang_sau_{den}', 10 * q[0], 'điểm % / 10%', 'phép thử giả: xăng dầu của tháng SAU', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', p=q[4], ti_le_so_voi_that=q[0] / s0, loai='phep_thu_gia')
    for gname in ('giao_duc', 'buu_chinh_vien_thong', 'y_te', 'may_mac', 'van_hoa_giai_tri', 'nha_o_dien_nuoc_vlxd', 'an_uong', 'thiet_bi_gia_dinh', 'khac', 'do_uong_thuoc_la', 'giao_thong'):
        y1, X1 = ky_(X4(F), nhom[gname].reindex(TH), '2018-05', '2026-11'); m1 = hac(y1, X1); q0, q3 = tong(m1, ['b0']), tong(m1, bb); ghi(f'4_nhom_{gname}', 10 * q0[0], '% giá nhóm / +10% xăng dầu, ngay trong tháng', 'như 4C, từng nhóm hàng', mau(y1.index), m1.nobs, 10 * q0[2], 10 * q0[3], 'khoảng 95%', 3, 'xang_cpi', p=q0[4], sau_3_thang=10 * q3[0], p_3_thang=q3[4], loai='phep_thu_gia' if gname in ('giao_duc', 'buu_chinh_vien_thong', 'y_te') else 'theo_nhom')
    # thêm 25/12/2026 (mục 29): các phép thử ghi trước, chạy với chuỗi F của bản mã đầu, để nói được là bản nào cũng qua
    Xn = X4(F_nham); Xn['sau1'] = F_nham.shift(-1); y1, X1 = ky_(Xn, C, '2018-05', '2026-11'); m1 = hac(y1, X1); q = tong(m1, ['sau1'])
    ghi('4_ban_ma_dau_F_thang_sau', 10 * q[0], 'điểm % / 10%', 'phép thử giả: xăng dầu của tháng SAU, chuỗi F bản mã đầu', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', p=q[4], loai='phep_thu_gia')
    for gname in ('giao_duc', 'buu_chinh_vien_thong', 'giao_thong'):
        y1, X1 = ky_(X4(F_nham), nhom[gname].reindex(TH), '2018-05', '2026-11'); m1 = hac(y1, X1); q = tong(m1, ['b0']); ghi(f'4_ban_ma_dau_{gname}', 10 * q[0], '% giá nhóm / +10% xăng dầu, ngay trong tháng', 'như 4_nhom, chuỗi F bản mã đầu', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'xang_cpi', p=q[4], loai='phep_thu_gia')
    # Brent thẳng tới CPI, và so với Q1 × Q4
    s = thang_brent('insee_usd'); b = (np.log(s * fx_t.reindex(s.index)).diff() * 100).reindex(TH)
    s2 = thang_brent('ecb_usd'); b2 = (np.log(s2 * fx_t.reindex(s2.index)).diff() * 100).reindex(TH); X_t = tre(tx, range(5)).add_prefix('t_')
    for ten, bs, tu, den in (('2018_2025', b, '2018-05', '2025-12'), ('2018_10_2026_insee', b, '2018-05', '2026-10'), ('2018_10_2026_ecb', b2, '2018-05', '2026-10'), ('10_2015_2025', b, '2015-10', '2025-12')):
        for L in (3, 5):
            X = pd.concat([Z, tre(bs, range(L + 1)), X_t], axis=1); y1, X1 = ky_(X, C, tu, den); X1 = X1.loc[:, (X1 != 0).any()]; m1 = hac(y1, X1); q = tong(m1, [f'b{k}' for k in range(L + 1)]); ghi(f'4G_brent_cpi_{ten}_tre{L}', 10 * q[0], 'điểm % CPI / +10% Brent, cộng dồn', f'Brent (đồng) thẳng tới CPI, có biến thuế, trễ 0–{L} tháng', mau(y1.index), m1.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 3, 'kiem_cheo', p=q[4])
    tich = gia('1E_xang_dau_chinh')['gia_tri'] * gia('4C_chinh_3thang')['gia_tri']; ghi('4G_tich_Q1_Q4', tich, 'điểm % CPI / +10% Brent', 'nhân: % xăng dầu trên Brent (1E) × CPI trên xăng dầu (4C)', '', 1, the=3, qh='kiem_cheo', tich_voi_quyen_so_359=gia('1E_xang_dau_chinh')['gia_tri'] * .359, tich_voi_453=gia('1E_xang_dau_chinh')['gia_tri'] * .453)
    return M

# ---------- Q5 ----------
TEN_N = {'an_uong': 'Hàng ăn và dịch vụ ăn uống', 'do_uong_thuoc_la': 'Đồ uống và thuốc lá', 'may_mac': 'May mặc, mũ nón, giày dép', 'nha_o_dien_nuoc_vlxd': 'Nhà ở và vật liệu xây dựng', 'thiet_bi_gia_dinh': 'Thiết bị và đồ dùng gia đình', 'y_te': 'Thuốc và dịch vụ y tế', 'giao_thong': 'Giao thông', 'buu_chinh_vien_thong': 'Bưu chính viễn thông', 'giao_duc': 'Giáo dục', 'van_hoa_giai_tri': 'Văn hoá, giải trí và du lịch', 'khac': 'Hàng hoá và dịch vụ khác'}
def qsn(g_, ky):
    p = '2020-2025' if ky <= '2025-10' else '2025-2030'; t = TEN_N[g_]; t = 'Thông tin và truyền thông' if g_ == 'buu_chinh_vien_thong' and p == '2025-2030' else t
    return float(qs[qs.giai_doan.str.startswith(p) & (qs.nhom == t) & qs.cach_co_so.str.startswith('Cục')].quyen_so_pct.iloc[0]) / 100
def chay_5(M):
    y = cpi.cpi_yoy_pct; t0 = '2025-12'; nam = [k for k in TH if k.startswith('2026')]; dinh = y[nam].idxmax(); cuoi = '2026-11'
    for ten, k in (('12_2025', t0), ('dinh', dinh), ('10_2026', '2026-10'), ('11_2026', cuoi)): ghi(f'5_yoy_{ten}', y[k], '% so cùng kỳ', 'CPI, Cục Thống kê', k, 1, the=3, qh='nam_2026')
    wmoi = {'359': 3.59, '453': 4.53, 'suy_giao_thong': 10 * gia('4B2_tu_11_2025_F_yoy')['gia_tri']}; m = M['den2025']; bb = [f'b{k}' for k in range(4)]; be, V = m.params[bb].values, m.cov_params().loc[bb, bb].values
    rut = np.random.default_rng(RNG).multivariate_normal(be, V, 5000); S, Ss = be.sum(), np.sqrt(V.sum())
    # sửa 25/12/2026 (mục 27 của phuong-phap-ghi-them.md): mốc 12/2025 suy ngược từ số so cùng kỳ Cục Thống kê nêu cho 1/2026, thay cho nhân dồn 12 tháng chuỗi F
    nguoc = lambda k: 100 * ((1 + YOY[k] / 100) * np.prod(1 + F.loc['2025-01':'2025' + k[4:]] / 100) / np.prod(1 + F.loc['2026-01':k] / 100) - 1); fy_cu = 100 * (np.prod(1 + F.loc['2025-01':t0] / 100) - 1)
    fy0 = nguoc('2026-01'); fyoy = {t0: fy0, **{k: YOY[k] for k in nam}}
    ghi('5_xang_dau_yoy_12_2025', fy0, '% so cùng kỳ', 'suy ngược một tháng từ số Cục Thống kê nêu cho 1/2026 (−9,62%); cơ quan này không nêu tháng 12/2025', t0, 1, the=3, qh='nam_2026', suy_nguoc_tu_thang_2=nguoc('2026-02'), cach_cu=fy_cu, ghi_chu='Cách cũ nhân dồn 12 tháng chuỗi F, ra thấp hơn vì sai số cộng lại.')
    def cua12(s, k): i = TH.index(k); return s.iloc[i - 11:i + 1].sum()
    ny = doc('cpi_viet_nam_nhom').pivot(index='ky', columns='nhom', values='yoy_pct'); Wm = {gn: qsn(gn, '2026-01') for gn in TEN_N}
    doan = [('tang', t0, dinh, 'đoạn tăng'), ('giam_tu_dinh', dinh, cuoi, 'đỉnh tới 11/2026'), ('giam_thang11', '2026-10', cuoi, 'riêng tháng 11/2026'), ('ca_nam', t0, cuoi, '12/2025 tới 11/2026')]
    for ten, a, b, mt in doan:
        that = y[b] - y[a]; i, j = TH.index(a), TH.index(b); tl = lambda v: v / that if ten != 'ca_nam' else None
        ghi(f'5_{ten}_that', that, 'điểm %', 'CPI so cùng kỳ đổi, ' + mt, f'{a} → {b}', 1, the=3, qh='nam_2026')
        for wn, w in wmoi.items():                                  # kiểu Cục Thống kê: quyền số × % so cùng kỳ
            v = w / 100 * (fyoy[b] - fyoy[a]); ghi(f'5_{ten}_truc_tiep_w{wn}', v, 'điểm %', 'xăng dầu trực tiếp = quyền số rổ mới × hiệu hai số so cùng kỳ (kiểu Cục Thống kê)', f'{a} → {b}', j - i, the=3, qh='nam_2026', quyen_so=w, con_lai=that - v, ti_le=tl(v))
            for fn, Fs in (('', F), ('_Fyoy', FYOY)):                # đúng công thức đã ghi trước: cộng các tháng
                ws = pd.Series([w_cu(k) if k <= '2025-10' else w for k in TH], index=TH) / 100; c = ws * Fs; v = cua12(c, b) - cua12(c, a)
                ghi(f'5_{ten}_cong_thang_w{wn}{fn}', v, 'điểm %', 'xăng dầu trực tiếp theo đúng phuong-phap.md: cộng quyền số × F của 12 tháng' + (', F của 2026 suy từ so cùng kỳ' if fn else ''), f'{a} → {b}', j - i, the=3, qh='nam_2026', phan_thang_moi=c.iloc[i + 1:j + 1].sum(), phan_nen_nam_truoc=-c.iloc[i - 11:j - 11].sum(), con_lai=that - v, ti_le=tl(v), loai='do_vung')
        v = S * (fyoy[b] - fyoy[a]); lo, hi = sorted(((S - 1.96 * Ss) * (fyoy[b] - fyoy[a]), (S + 1.96 * Ss) * (fyoy[b] - fyoy[a])))
        ghi(f'5_{ten}_ca_vong_hai', v, 'điểm %', 'gồm cả vòng hai: tổng hệ số 4C (ước chỉ tới 12/2025) × hiệu hai số so cùng kỳ', f'{a} → {b}', j - i, lo, hi, 'khoảng 95% của hệ số', 3, 'nam_2026', con_lai=that - v, ti_le=tl(v), tong_he_so=10 * S)
        for fn, Fs in (('', F), ('_Fyoy', FYOY)):
            Fm = np.column_stack([Fs.shift(k).values for k in range(4)]); tac = pd.Series(Fm @ be, index=TH); R = Fm @ rut.T; R = R[j - 11:j + 1].sum(0) - R[i - 11:i + 1].sum(0); v = cua12(tac, b) - cua12(tac, a)
            ghi(f'5_{ten}_ca_vong_hai_cong_thang{fn}', v, 'điểm %', 'gồm cả vòng hai, đúng phuong-phap.md: hệ số 4C theo từng độ trễ áp vào F' + (', F của 2026 suy từ so cùng kỳ' if fn else ''), f'{a} → {b}', j - i, *np.percentile(R, [2.5, 97.5]), 'khoảng 95% của hệ số', 3, 'nam_2026', con_lai=that - v, ti_le=tl(v), loai='do_vung')
        s_all = 0
        for gn, w in Wm.items(): v = w * (ny[gn][b] - ny[gn][a]); s_all += v; ghi(f'5_{ten}_nhom_{gn}', v, 'điểm %', 'quyền số rổ mới đã công bố × hiệu hai số so cùng kỳ', f'{a} → {b}', j - i, the=3, qh='nam_2026', loai='theo_nhom', yoy_dau=ny[gn][a], yoy_cuoi=ny[gn][b])
        ghi(f'5_{ten}_nhom_cong', s_all, 'điểm %', 'cộng 11 nhóm, để so với số thật', f'{a} → {b}', 11, the=3, qh='nam_2026', lech_so_voi_that=s_all - that, loai='kiem_du_lieu')
    I = (1 + C / 100)
    for b in ('2026-03', dinh, '2026-07', '2026-10', cuoi):
        i, j = TH.index(t0), TH.index(b); v = 100 * (I.iloc[i + 1:j + 1].prod() - 1); f = 100 * ((1 + FYOY.iloc[i + 1:j + 1] / 100).prod() - 1); f1 = 100 * ((1 + F.iloc[i + 1:j + 1] / 100).prod() - 1)
        ghi(f'5_muc_{b}', v, '% so 12/2025', 'CPI cộng dồn', b, j - i, the=3, qh='nam_2026', xang_dau_doi=f, xang_dau_doi_chuoi_F=f1, **{f'truc_tiep_w{k}': w / 100 * f for k, w in wmoi.items()}, ca_vong_hai=S * f, cung_ky_trung_vi_nam_khac=float(np.median([100 * (I.iloc[TH.index(f'{n - 1}-12') + 1:TH.index(f"{n}{b[4:]}") + 1].prod() - 1) for n in range(2016, 2026)])))
    assert '12,34%' in _bc['c12']['trich_nguyen_van'] and '1,63' in _bc['c22']['trich_nguyen_van'] and '1,35' in _bc['c23']['trich_nguyen_van']
    ghi('5_binh_quan_11thang', cpi.cpi_binh_quan_pct[cuoi], '% bình quân 11 tháng', 'CPI, Cục Thống kê', '1–11/2026', 11, the=3, qh='nam_2026', nso_neu_nhien_lieu=12.34, nhom_giao_thong_gop=.65, nso_doan_ca_nam=1.35, **{f'truc_tiep_w{k}': w / 100 * 12.34 for k, w in wmoi.items()})
    ghi('5_thang3', C['2026-03'], '% so tháng trước', 'CPI', '2026-03', 1, the=3, qh='nam_2026', xang_dau=FYOY['2026-03'], nso_doan_truoc=1.63, nhom_giao_thong_gop=1.28, **{f'truc_tiep_w{k}': w / 100 * FYOY['2026-03'] for k, w in wmoi.items()})
    for fn, Fs in (('', F), ('_Fyoy', FYOY)):
        duv = X4(Fs).reindex(nam)[m.model.exog_names] @ m.params; e = C[nam] - duv; r0 = np.sqrt((C[nam] - X4(Fs * 0).reindex(nam)[m.model.exog_names] @ m.params).pow(2).mean())
        for k in nam: ghi(f'5_du_{k}{fn}', e[k], 'điểm %', 'CPI thật trừ CPI mà 4C (ước tới 12/2025) đoán', k, 1, the=3, qh='nam_2026', that=C[k], doan=duv[k], F=Fs[k], loi_that=cpi.loi_mom_pct[k], loai='chi_tiet')
        ghi(f'5_ngoaimau_rmse{fn}', np.sqrt((e ** 2).mean()), 'điểm %/tháng', 'đoán CPI từng tháng 2026 bằng 4C ước tới 12/2025', '1–11/2026', 11, the=3, qh='xang_cpi', rmse_khong_dung_xang_dau=r0, ti_so=np.sqrt((e ** 2).mean()) / r0, cong_don_du=e.sum(), loai='ngoai_mau')
    # thêm 25/12/2026 sau khi soát: phần còn lại của đoạn tăng, và đoạn tăng nếu thuế vẫn như đầu 2026
    lon = sum(gia(f'5_tang_nhom_{g_}')['gia_tri'] for g_ in ('nha_o_dien_nuoc_vlxd', 'an_uong', 'y_te')); cl = {k: y[dinh] - y[t0] - lon - gia(f'5_tang_truc_tiep_w{k}')['gia_tri'] for k in wmoi}
    ghi('5_tang_phan_con_lai', cl['453'], 'điểm %', 'mức tăng thật trừ xăng dầu trực tiếp, nhà ở, ăn uống, y tế', f'{t0} → {dinh}', 1, min(cl.values()), max(cl.values()), 'ba quyền số', 3, 'nam_2026')
    dg = {}
    for sp in ('ron95', 'e5', 'diesel'):
        P5, _T5 = bq_ngay(sp, dinh + '-01', dinh + '-31'); N5 = truoc_thue(P5, *thue(dinh + '-15', sp)[:3]); dg[sp] = 100 * (sau_thue(N5, *thue('2026-03-01', sp)[:3]) / P5 - 1)
        ghi(f'5_thue_cu_{sp}_pct', dg[sp], '% so với giá thật', 'giá bình quân tháng 5/2026 nếu thuế môi trường, tiêu thụ đặc biệt, giá trị gia tăng vẫn như đầu 2026', dinh, 1, the=3, qh='nam_2026', gia_that=P5, gia_neu_giu_thue=P5 * (1 + dg[sp] / 100), ghi_chu='Giữ nguyên giá thế giới, quỹ bình ổn và thuế nhập khẩu.')
    fx_ = A_MOI * dg['ron95'] + B_MOI * dg['diesel']; dy = (1 + fyoy[dinh] / 100) * fx_; kq_ = {k: w / 100 * dy for k, w in wmoi.items()}
    ghi('5_tang_them_neu_giu_thue', kq_['453'], 'điểm %', 'quyền số × phần số so cùng kỳ của xăng dầu cao thêm nếu thuế vẫn như đầu 2026 (kiểu Cục Thống kê, như 5_tang_truc_tiep)', dinh, 1, min(kq_.values()), max(kq_.values()), 'ba quyền số', 3, 'nam_2026', xang_dau_dat_them_pct=fx_, yoy_cao_them=dy, cach_don_gian_w359=.0359 * fx_, cach_don_gian_w453=.0453 * fx_, ghi_chu='Phép tính giả định, không phải số đo. Giữ nguyên giá thế giới, quỹ và thuế nhập khẩu.')
    P = {(k['id'].split('_')[2], '_'.join(k['id'].split('_')[3:])): k['pct'] for k in KQ if k['id'].startswith('3A_2027_')}
    for ph in ('het_han', 'het_han_cong_nhap_khau_toi_da', 'phuong_an_1', 'phuong_an_2'):
        f = A_MOI * P['e10', ph] + B_MOI * P['diesel', ph]; q = gia('4C_chinh_3thang')
        ghi(f'5_2027_{ph}', 4.53 / 100 * f, 'điểm % CPI', 'đổi thuế 1/1/2027 → xăng dầu → CPI, phần trực tiếp, quyền số 4,53', '1/2027, giá thế giới đứng yên', 1, 3.59 / 100 * f, wmoi['suy_giao_thong'] / 100 * f, 'quyền số 3,59 và quyền số suy từ nhóm giao thông', 3, 'nam_2027', xang_dau_pct=f, sau_3_thang_theo_4C=f / 10 * q['gia_tri'], sau_3_thang_thap=f / 10 * q['khong_chac']['thap'], sau_3_thang_cao=f / 10 * q['khong_chac']['cao'], ghi_chu='So với giá 24/12/2026.')
