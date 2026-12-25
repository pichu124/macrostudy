"""Thẻ 2: Brent, USD/VND và thuế tới giá bán lẻ xăng dầu."""
from chung import *

TEN = dict(e5='xăng E5', ron95='xăng RON95', diesel='dầu diesel', e10='xăng E10')
CGIA = dict(e5='xang_e5ron92_dl', ron95='xang_ron95iii_dl', e10='xang_e10ron95iii_dl', diesel='dau_diesel_005s_dl')
CHI_THUE = [d(x) for x in ('2019-01-01', '2023-01-01', '2025-07-01', '2026-07-01', '2026-11-01')]

# ---------- tỷ giá ngày, Brent ngày ----------
fx = doc('usd_vnd_thang'); fx['v'] = fx.wb_binh_quan.fillna(fx.uoc_noi_bang_nso); fx = fx[fx.v.notna()]
fx_t = fx.set_index('ky').v
_moc = pd.to_datetime(fx.ky + '-15'); fx_n = pd.Series(fx.v.values, index=_moc).resample('D').interpolate('linear')
fx_n = fx_n.reindex(pd.date_range(fx_n.index[0], '2026-12-31')).ffill()
br = doc('brent_ngay'); br['ngay'] = pd.to_datetime(br.ngay); br_n = br.set_index('ngay').usd_thung
HET_BRENT = br_n.index.max()
brv_n = (br_n * fx_n.reindex(br_n.index) / LIT).dropna()

# ---------- giá từng kỳ ----------
g = doc('gia_ban_le_tung_ky'); g['ngay'] = pd.to_datetime(g.ngay)
LICH = [x for x in g.ngay if x not in CHI_THUE]                    # kỳ thường và kỳ bất thường
def bang(sp, bo_chi_thue=False):
    x = g[['ngay', CGIA[sp]]].dropna().rename(columns={CGIA[sp]: 'P'}).copy()
    if bo_chi_thue: x = x[~x.ngay.isin(CHI_THUE)]
    th = [thue(t, sp) for t in x.ngay]; x['v'], x['m'], x['s'], x['n_mfn'] = zip(*th)
    x['N'] = truoc_thue(x.P, x.v, x.m, x.s); x['T'] = (1 + x.v) * (1 + x.s)
    def cua_so(t, S):
        truoc = [k for k in LICH if k < t]; a = truoc[-1] if truoc else t - pd.Timedelta(days=15)
        w = S[(S.index >= a) & (S.index < t)]
        return w.mean() if len(w) else S[S.index < t].iloc[-1]
    ok = x.ngay <= HET_BRENT
    for c, S in (('B', brv_n), ('Bu', br_n)): x[c] = [cua_so(t, S) if o else np.nan for t, o in zip(x.ngay, ok)]
    giu, cuoi = [], None                                          # gộp kỳ: cách kỳ giữ trước >= 5 ngày
    for t in x.ngay:
        k = cuoi is None or (t - cuoi).days >= 5
        giu.append(k); cuoi = t if k else cuoi
    return x.assign(giu=giu).set_index('ngay')
KY = {sp: bang(sp) for sp in ('e5', 'ron95', 'diesel')}
KY2 = {sp: bang(sp, True) for sp in ('e5', 'ron95', 'diesel')}

def mau(sp, tre_n=2, tu='2018-06-01', den='2025-12-31', loga=False, nguon=None, bo=None, cotB='B'):
    x = (nguon or KY)[sp]; x = x[x.giu]
    f = (lambda z: np.log(z)) if loga else (lambda z: z)
    dN, dB = f(x.N).diff(), f(x[cotB]).diff()
    X = sm.add_constant(tre(dB, range(tre_n + 1)))
    ok = (x.index >= d(tu)) & (x.index <= d(den)) & x.B.notna()
    if bo is not None: ok &= ~np.isin(x.index.year, bo)
    return dN[ok], X[ok], x[ok]

# ---------- điều kiện quy đổi ----------
def bq_ngay(sp, tu, den):
    """Bình quân ngày của P và T trong khoảng (giá đang áp dụng từng ngày)."""
    x = g[['ngay', CGIA[sp]]].dropna().set_index('ngay')[CGIA[sp]]
    ng = pd.date_range(tu, den); P = x.reindex(x.index.union(ng)).ffill().reindex(ng)
    T = np.array([(1 + thue(t, sp)[0]) * (1 + thue(t, sp)[2]) for t in ng]); return P.mean(), T.mean()
DK = {}
fin = doc('CHI_TREN_MAY_TAM_finhay_thang').set_index('ky')         # chỉ dùng trong bộ nhớ, không chép số ra ngoài
for ten, tu, den, B in (('2025', '2025-01-01', '2025-12-31', brv_n['2025'].mean()),
                        ('12/2026', '2026-12-01', '2026-12-23', fin.brent_ky_han_bz_usd['2026-12'] * fin.usdvnd_dong_cua['2026-12'] / LIT)):
    for sp in ('e5', 'ron95' if ten == '2025' else 'e10', 'diesel'):
        P, T = bq_ngay(sp, tu, den); DK[ten, 'xang95' if sp in ('ron95', 'e10') else sp] = dict(P=P, T=T, B=B, sp=sp)
        ghi(f'dk_{ten}_{sp}', P, 'đồng/lít', 'giá trần bình quân theo ngày', ten, len(pd.date_range(tu, den)), the=2, qh='dieu_kien',
            ghi_chu='Điều kiện để quy ra %. Nêm thuế T kèm theo.' + (' Brent tháng 12/2026 là giá kỳ hạn của Finhay, dùng trong bộ nhớ, không ghi số.' if ten != '2025' else ''),
            nem_thue=T, brent_dong_lit=B if ten == '2025' else None)
def ra_pct(S, dk): return 10 * S * dk['B'] * dk['T'] / dk['P']     # % giá bán lẻ cho +10% Brent, từ số đồng/đồng
def ra_dong(S, dk): return .1 * S * dk['B'] * dk['T']

def chay_1b():
    bn = {}
    for sp in ('e5', 'diesel', 'ron95'):
        y, X, x = mau(sp); m = hac(y, X); c = ['b0', 'b1', 'b2']; S, se, lo, hi, p = tong(m, c); kl, kh = khoi(y, X, c)
        bn[sp] = dict(S=S, lo=lo, hi=hi, m=m, se=se)
        ghi(f'1B_{sp}_tong', S, 'đồng giá trước thuế / đồng Brent', 'hồi quy từng kỳ, độ trễ 0–2 kỳ, Newey–West 6', '6/2018–12/2025', m.nobs, lo, hi, 'khoảng 95%', 2, 'brent',
            p=p, R2=m.rsquared, khoi_thap=kl, khoi_cao=kh, b0=m.params['b0'], b1=m.params['b1'], b2=m.params['b2'])
        for ten in ('2025', '12/2026'):
            dk = DK[ten, 'xang95' if sp == 'ron95' else sp]
            ghi(f'1B_{sp}_pct_{ten}', ra_pct(S, dk), '% giá bán lẻ / +10% Brent', 'từ 1B, quy về điều kiện ' + ten, '6/2018–12/2025', m.nobs, ra_pct(lo, dk), ra_pct(hi, dk), 'khoảng 95%', 2, 'brent')
            ghi(f'1B_{sp}_dong_{ten}', ra_dong(S, dk), 'đồng/lít / +10% Brent', 'từ 1B, quy về điều kiện ' + ten, '6/2018–12/2025', m.nobs, ra_dong(lo, dk), ra_dong(hi, dk), 'khoảng 95%', 2, 'brent')
        y2, X2, _ = mau(sp, den='2026-06-04'); m2 = hac(y2, X2); S2, _, l2, h2, p2 = tong(m2, c); kl, kh = khoi(y2, X2, c)
        ghi(f'1B_{sp}_tong_ca2026', S2, 'đồng giá trước thuế / đồng Brent', '1B, thêm 2026', '6/2018–4/6/2026', m2.nobs, l2, h2, 'khoảng 95%', 2, 'brent', R2=m2.rsquared, khoi_thap=kl, khoi_cao=kh, p=p2)
        # độ vững
        def th(ten, mo_ta, **k):
            y, X, _ = mau(sp, **k); cc = [q for q in X.columns if q.startswith('b')]; m = hac(y, X); S, _, lo, hi, p = tong(m, cc)
            u = 'co giãn: % giá trước thuế / % Brent' if k.get('loga') else 'đồng giá trước thuế / đồng Brent'
            ghi(f'1B_{sp}_vung_{ten}', S, u, '1B: ' + mo_ta, f"{k.get('tu', '6/2018')} – {k.get('den', '12/2025')}", m.nobs, lo, hi, 'khoảng 95%', 2, 'brent', p=p, R2=m.rsquared, loai='do_vung')
        for L in (0, 1, 4, 6): th(f'tre{L}', f'độ trễ 0–{L} kỳ', tre_n=L)
        for nam in range(2018, 2026): th(f'bo{nam}', f'bỏ năm {nam}', bo=[nam])
        th('bo2020_2022', 'bỏ cả 2020 và 2022', bo=[2020, 2022])
        th('nhip15', 'chỉ nhịp 15 ngày', den='2021-12-31'); th('nhip10', 'chỉ nhịp 10 ngày', tu='2022-01-02', den='2023-11-22'); th('nhip7', 'chỉ nhịp 7 ngày', tu='2023-11-23')
        th('log', 'logarit', loga=True); th('bo_chi_thue', 'bỏ 3 kỳ chỉ đổi thuế khỏi chuỗi', nguon=KY2); th('2026', 'chỉ 2026', tu='2026-01-01', den='2026-06-04')
        # lên và xuống
        y, X, x = mau(sp); z = (KY[sp][KY[sp].giu].B).diff(); up, dn = z.clip(lower=0), z.clip(upper=0)
        Xa = pd.concat([tre(up, range(3)).add_prefix('len_'), tre(dn, range(3)).add_prefix('xuong_')], axis=1).loc[X.index]; ma = hac(y, sm.add_constant(Xa))
        cu, cd = [f'len_b{k}' for k in range(3)], [f'xuong_b{k}' for k in range(3)]
        Su, Sd = tong(ma, cu), tong(ma, cd); w = np.array([1. if q in cu else -1. if q in cd else 0. for q in ma.model.exog_names]); t = ma.t_test(w)
        for t0, q in (('len', Su), ('xuong', Sd)): ghi(f'1B_{sp}_{t0}', q[0], 'đồng giá trước thuế / đồng Brent', f'1B, tách Brent {"lên" if t0 == "len" else "xuống"}', '6/2018–12/2025', ma.nobs, q[2], q[3], 'khoảng 95%', 2, 'brent', loai='do_vung')
        ghi(f'1B_{sp}_len_tru_xuong', float(np.squeeze(t.effect)), 'đồng/đồng', '1B, chênh lên trừ xuống', '6/2018–12/2025', ma.nobs, float(np.squeeze(t.effect)) - 1.96 * float(np.squeeze(t.sd)), float(np.squeeze(t.effect)) + 1.96 * float(np.squeeze(t.sd)), 'khoảng 95%', 2, 'brent', p=float(np.squeeze(t.pvalue)), loai='do_vung')
        cu1, cd1 = ma.params['len_b0'], ma.params['xuong_b0']
        ghi(f'1B_{sp}_len_ngay', cu1, 'đồng/đồng', '1B, phần truyền ngay trong kỳ khi Brent lên', '6/2018–12/2025', ma.nobs, *ma.conf_int().loc['len_b0'], 'khoảng 95%', 2, 'brent', loai='do_vung')
        ghi(f'1B_{sp}_xuong_ngay', cd1, 'đồng/đồng', '1B, phần truyền ngay trong kỳ khi Brent xuống', '6/2018–12/2025', ma.nobs, *ma.conf_int().loc['xuong_b0'], 'khoảng 95%', 2, 'brent', loai='do_vung')
        # ngoài mẫu: đoán các kỳ 2026
        y6, X6, _ = mau(sp, tu='2026-01-01', den='2026-06-04'); du = X6 @ bn[sp]['m'].params
        r1, r0 = np.sqrt(((y6 - du) ** 2).mean()), np.sqrt((y6 ** 2).mean())
        ghi(f'1B_{sp}_ngoaimau_rmse', r1, 'đồng/lít', 'ước tới 12/2025, đoán ΔN các kỳ 1/1–4/6/2026', '1/1–4/6/2026', len(y6), the=2, qh='brent', kieu='', rmse_cau_khong_doi=r0, ti_so=r1 / r0,
            tuong_quan=np.corrcoef(y6, du)[0, 1], cong_don_that=y6.sum(), cong_don_doan=du.sum(), loai='ngoai_mau')
    return bn

def chay_1a(S_doi=None):
    """Công thức luật. Tỷ trọng giá thế giới 21/9/2022 đọc từ văn bản đã mở; chi phí khác K coi như không đổi theo đồng."""
    vb = open(GOC + 'van-ban/xdcs_premium.txt').read(); r = {}
    a = re.search(r'khoảng (\d+,\d+) - (\d+,\d+)% đối với xăng và khoảng (\d+,\d+)% đối với dầu diesel \(tính tại kỳ điều hành ngày 21/9/2022\)', vb)
    xl, xh, di = (float(q.replace(',', '.')) / 100 for q in a.groups())
    moc = d('2022-09-21')
    for sp, w in (('e5', xl), ('ron95', xh), ('diesel', di)):
        k = KY[sp].loc[moc]; W = w * k.P; K = k.N - W; r[sp] = K
        ghi(f'1A_{sp}_chi_phi_khac', K, 'đồng/lít', 'giá trước thuế trừ giá thế giới (tỷ trọng công bố)', '21/9/2022', 1, the=2, qh='brent', kieu='', gia_the_gioi=W, ty_trong=w,
            ghi_chu='Gồm chi phí về cảng, chi phí và lợi nhuận định mức, trích quỹ, thuế nhập khẩu. Nguồn chỉ nói khoảng 61,13–64,71% cho xăng; gán số thấp cho E5, số cao cho RON95 là suy đoán.')
        for ten in ('2019', '21/9/2022', '2025', '12/2026'):
            if ten == '21/9/2022': P, T, B = k.P, k['T'], k.B
            elif ten == '2019': P, T = bq_ngay(sp, '2019-01-01', '2019-12-31'); B = brv_n['2019'].mean()
            else: q = DK[ten, 'xang95' if sp == 'ron95' else sp]; P, T, B = q['P'], q['T'], q['B']
            s2 = q['sp'] if ten == '12/2026' else sp
            m_ = thue(dict(zip(('2019', '21/9/2022', '2025', '12/2026'), ('2019-06-01', '2022-09-21', '2025-06-01', '2026-12-10')))[ten], s2)[1]
            v_ = {'2019': .10, '21/9/2022': .10, '2025': .09, '12/2026': 0.}[ten]
            N = truoc_thue(P, v_, m_, T / (1 + v_) - 1); Wt = N - K
            thap = 10 * B * (1 - CON[s2]) * T / P; cao = 10 * Wt * T / P
            thap, cao = min(thap, cao), max(thap, cao)
            ghi(f'1A_{sp}_pct_{ten}', (thap + cao) / 2, '% giá bán lẻ / +10% Brent', 'công thức luật; hai giả định: chênh lọc dầu đứng yên, hoặc giá thành phẩm tăng cùng % với Brent', ten, 1, thap, cao, 'hai giả định', 2, 'brent',
                ty_trong_the_gioi=Wt / P, ghi_chu='VAT 2025 lấy trung bình 10% và 8%.' if ten == '2025' else ('Mặt hàng E10 thay RON95.' if s2 == 'e10' else ''))
    # kiểm công thức bằng giá thành phẩm thật, kỳ 7/3/2026 (nguồn đã mở)
    t = open(GOC + 'tai-ve/xdcs/moi/capbach_2026.txt').read(); s = lambda q: float(q.replace(',', '.'))
    a = re.search(r'(\d+,\d+) USD/thùng xăng RON92 dùng để pha chế xăng E5RON92 \(tăng (\d+,\d+).*?(\d+,\d+) USD/thùng xăng RON95 \(tăng (\d+,\d+).*?(\d+,\d+) USD/thùng dầu điêzen 0,05S \(tăng (\d+,\d+)', t).groups()
    for sp, W1, dW in (('e5', s(a[0]), s(a[1])), ('ron95', s(a[2]), s(a[3])), ('diesel', s(a[4]), s(a[5]))):
        k = KY[sp]; sau, tr = k.loc[d('2026-03-07')], k.loc[d('2026-03-05')]; tg = fx_t['2026-03']
        ly = dW * tg / LIT * (1 - CON[sp]) * sau['T']; that = sau.P - tr.P
        ghi(f'1A_{sp}_kiem_7thang3', that / ly, 'lần (thật / công thức)', 'công thức luật chạy với giá thành phẩm thế giới thật', '5→7/3/2026', 1, the=2, qh='brent', kieu='', doi_that=that, doi_theo_cong_thuc=ly, gia_thanh_pham_usd=W1, doi_usd=dW, loai='kiem_cong_thuc',
            ghi_chu='Kỳ này không trích, không chi quỹ. Tỷ giá lấy bình quân tháng của Ngân hàng Thế giới; chưa kể thuế nhập khẩu.')
    return r

def chay_1c():
    w = brv_n.rolling(10).mean().dropna(); w = w[w.index >= '2018-01-01']; u = br_n.rolling(10).mean().reindex(w.index)
    # đỉnh đáy theo USD, ngưỡng đảo chiều 20%
    ng, i_hi, i_lo, huong = [], 0, 0, 0; v = u.values
    for i in range(1, len(v)):
        if v[i] > v[i_hi]: i_hi = i
        if v[i] < v[i_lo]: i_lo = i
        if huong >= 0 and v[i] <= v[i_hi] * .8: ng.append((i_hi, 'dinh')); huong = -1; i_lo = i
        elif huong <= 0 and v[i] >= v[i_lo] * 1.2: ng.append((i_lo, 'day')); huong = 1; i_hi = i
    ng = [(w.index[i], t) for i, t in ng]; ra = {}
    for sp in ('e5', 'ron95', 'diesel'):
        x = KY[sp]; gt = lambda t, c: x.loc[x.index <= t, c].iloc[-1]; dot = []
        for (a, ta), (b, tb) in zip(ng, ng[1:]):
            a2, b2 = a + pd.Timedelta(days=14), b + pd.Timedelta(days=14)
            if x.index[0] > a2: continue
            dN = gt(b2, 'N') - gt(a2, 'N'); dB = w[b] - w[a]
            dot.append(dict(tu=str(a.date()), den=str(b.date()), chieu='len' if tb == 'dinh' else 'xuong', brent_pct=(u[b] / u[a] - 1) * 100, dB=dB, dN=dN, ti_so=dN / dB, co_gian=np.log(gt(b2, 'N') / gt(a2, 'N')) / np.log(w[b] / w[a]), P_dau=gt(a2, 'P'), P_cuoi=gt(b2, 'P')))
        t = pd.DataFrame(dot); ra[sp] = t
        for i, q in t.iterrows(): ghi(f'1C_{sp}_dot{i + 1}', q.ti_so, 'đồng giá trước thuế / đồng Brent', 'so từng đợt Brent đảo chiều ≥20%', f'{q.tu} → {q.den}', 1, the=2, qh='brent', chieu=q.chieu, brent_doi_pct=q.brent_pct, doi_gia_truoc_thue=q.dN, doi_brent_dong_lit=q.dB, co_gian=q.co_gian, loai='chi_tiet')
        for ten, z in (('tat_ca', t), ('truoc2026', t[t.den < '2026-01-01']), ('len', t[t.chieu == 'len']), ('xuong', t[t.chieu == 'xuong'])):
            ghi(f'1C_{sp}_trung_vi_{ten}', z.ti_so.median(), 'đồng giá trước thuế / đồng Brent', 'trung vị các đợt', '2018–6/2026', len(z), z.ti_so.quantile(.25), z.ti_so.quantile(.75), 'nửa giữa các đợt', 2, 'brent', so_dot_nguoc_chieu=int((z.ti_so <= 0).sum()), gop=z.dN.abs().sum() / z.dB.abs().sum())
        for ten in ('2025', '12/2026'):
            dk = DK[ten, 'xang95' if sp == 'ron95' else sp]; z = t[t.den < '2026-01-01'].ti_so
            ghi(f'1C_{sp}_pct_{ten}', ra_pct(z.median(), dk), '% giá bán lẻ / +10% Brent', 'từ 1C (các đợt trước 2026), quy về điều kiện ' + ten, '2018–2025', len(z), ra_pct(z.quantile(.25), dk), ra_pct(z.quantile(.75), dk), 'nửa giữa các đợt', 2, 'brent')
    return ra

def tuan(sp):
    x = KY2[sp].N; ng = pd.date_range('2018-05-06', '2026-06-07', freq='W-SUN')
    N = x.reindex(x.index.union(ng)).ffill().reindex(ng); B = brv_n.resample('W-SUN').mean().reindex(ng).ffill()
    return np.log(N), np.log(B)
def chay_1d():
    for sp in ('e5', 'ron95', 'diesel'):
        n, b = tuan(sp); K = 12
        for ten, den in (('chinh', '2025-12-31'), ('ca2026', '2026-06-07')):
            ok = (n.index >= d('2018-08-12')) & (n.index <= d(den)); X = sm.add_constant(tre(b.diff(), range(K + 1)))[ok]; y = n.diff()[ok]; m = hac(y, X, 8)
            cd = [tong(m, [f'b{j}' for j in range(k + 1)]) for k in range(K + 1)]; tot = cd[-1][0]
            t50 = next(k for k in range(K + 1) if cd[k][0] >= .5 * tot); t90 = next(k for k in range(K + 1) if cd[k][0] >= .9 * tot)
            kl, kh = khoi(y, X, [f'b{j}' for j in range(K + 1)], 12)
            for k in range(K + 1): ghi(f'1D_{sp}_{ten}_tuan{k}', cd[k][0], 'co giãn: % giá trước thuế / % Brent, cộng dồn', 'theo tuần, trễ 0–12', f'8/2018 – {den}', m.nobs, cd[k][2], cd[k][3], 'khoảng 95%', 2, 'brent', loai='duong_theo_tuan')
            ghi(f'1D_{sp}_{ten}_t50', t50, 'tuần sau tuần Brent đổi', 'tuần đầu tiên đạt 50% mức của tuần 12', f'8/2018 – {den}', m.nobs, the=2, qh='brent'); ghi(f'1D_{sp}_{ten}_t90', t90, 'tuần sau tuần Brent đổi', 'tuần đầu tiên đạt 90% mức của tuần 12', f'8/2018 – {den}', m.nobs, the=2, qh='brent')
            if ten == 'chinh':
                for dk_ten in ('2025', '12/2026'):
                    dk = DK[dk_ten, 'xang95' if sp == 'ron95' else sp]; v, mm, s, _ = thue('2025-06-01' if dk_ten == '2025' else '2026-12-10', dk['sp']); v = .09 if dk_ten == '2025' else v
                    h = truoc_thue(dk['P'], v, mm, s) * (1 + v) * (1 + s) / dk['P']      # % giá bán lẻ cho 1% giá trước thuế
                    for k in (0, 1, 2, 3, 4, 6, 8, 12): ghi(f'1D_{sp}_pct_{dk_ten}_tuan{k}', 10 * cd[k][0] * h, '% giá bán lẻ / +10% Brent, cộng dồn', 'từ 1D, quy về điều kiện ' + dk_ten, '8/2018–12/2025', m.nobs, 10 * cd[k][2] * h, 10 * cd[k][3] * h, 'khoảng 95%', 2, 'brent', dong_lit=.1 * cd[k][0] * h * dk['P'])
                # chia theo nhịp điều hành
                for nh, a0, b0 in (('nhip15', '2018-08-12', '2021-12-31'), ('nhip10', '2022-01-02', '2023-11-22'), ('nhip7', '2023-11-23', '2025-12-31')):
                    o = (n.index >= d(a0)) & (n.index <= d(b0)); Xn = sm.add_constant(tre(b.diff(), range(7)))[o]; mn = hac(n.diff()[o], Xn, 8); c = [tong(mn, [f'b{j}' for j in range(k + 1)])[0] for k in range(7)]
                    ghi(f'1D_{sp}_{nh}_t50', next(k for k in range(7) if c[k] >= .5 * c[-1]), 'tuần', 'như 1D nhưng trễ 0–6 tuần, ' + nh, f'{a0} – {b0}', mn.nobs, the=2, qh='brent', tong_6_tuan=c[-1], tuan0=c[0], tuan1=c[1], tuan2=c[2], loai='do_vung')
                    ghi(f'1D_{sp}_{nh}_t90', next(k for k in range(7) if c[k] >= .9 * c[-1]), 'tuần', 'như trên', f'{a0} – {b0}', mn.nobs, the=2, qh='brent', loai='do_vung')
                # thêm 25/12/2026 sau khi soát: mốc 90% có phụ thuộc số độ trễ đã cắt hay không (nhịp 7 ngày, cùng cửa sổ)
                for L_ in (4, 8, 10, 12):
                    o = (n.index >= d('2023-11-23')) & (n.index <= d('2025-12-31')); mn = hac(n.diff()[o], sm.add_constant(tre(b.diff(), range(L_ + 1)))[o], 8); c = [tong(mn, [f'b{j}' for j in range(k + 1)])[0] for k in range(L_ + 1)]
                    ghi(f'1D_{sp}_nhip7_cat{L_}_t90', next(k for k in range(L_ + 1) if c[k] >= .9 * c[-1]), 'tuần', f'như 1D nhịp 7 ngày nhưng cắt ở {L_} độ trễ', '2023-11-23 – 2025-12-31', mn.nobs, the=2, qh='brent', tong_cuoi=c[-1], tuan1=c[1], loai='do_vung')
                # phép thử giả: Brent 1–2 tuần sau
                Xg = X.copy(); Xg['sau1'] = b.diff().shift(-1); Xg['sau2'] = b.diff().shift(-2); mg = hac(y, Xg, 8); q = tong(mg, ['sau1', 'sau2'])
                ghi(f'1D_{sp}_gia_tuan_sau', q[0], 'co giãn', 'phép thử giả: Brent của 1–2 tuần SAU', '8/2018–12/2025', mg.nobs, q[2], q[3], 'khoảng 95%', 2, 'brent', p=q[4], ti_le_so_voi_that=q[0] / tot, loai='phep_thu_gia', sau1=mg.params['sau1'], sau2=mg.params['sau2'])
                # chiếu cục bộ
                for h_ in (0, 1, 2, 3, 4, 6, 8, 12):
                    yy = (n.shift(-h_) - n.shift(1)); bb = (b.shift(-h_) - b.shift(1)); XX = pd.concat([b.diff().rename('b0'), tre(b.diff(), range(1, 5)).add_prefix('kB_'), tre(n.diff(), range(1, 5)).add_prefix('kN_')], axis=1); o = ok & (n.index <= d(den) - pd.Timedelta(weeks=h_))
                    m1, m2 = hac(yy[o], sm.add_constant(XX[o]), 8 + h_), hac(bb[o], sm.add_constant(XX[o]), 8 + h_)
                    ghi(f'1D_{sp}_chieu_tuan{h_}', m1.params['b0'] / m2.params['b0'], 'co giãn: % giá trước thuế / % Brent', 'chiếu cục bộ, chia cho chính mức Brent đổi', '8/2018–12/2025', m1.nobs, (m1.params['b0'] - 1.96 * m1.bse['b0']) / m2.params['b0'], (m1.params['b0'] + 1.96 * m1.bse['b0']) / m2.params['b0'], 'khoảng 95% (coi mẫu số là chắc)', 2, 'brent', loai='duong_theo_tuan')

# ---------- theo tháng ----------
def thang_brent(cot):
    b = doc('brent_thang').set_index('ky'); s = b.eia_giao_ngay_usd.where(b.index <= '2026-05'); s = s.fillna(b[cot]); return s[s.index >= '2014-01']
def chi_so_thue(sp='ron95'):
    """ln giá bán lẻ nếu giá trước thuế đứng yên ở mức bình quân, chỉ thuế đổi; bình quân ngày trong tháng."""
    ng = pd.date_range('2015-06-01', '2026-12-23'); Nb = KY['diesel' if sp == 'diesel' else 'ron95'].N.mean(); ra = []
    for t in ng:
        s = sp if sp != 'ron95' or t < d('2026-06-04') else 'e10'; v, m, tt, _ = thue(t, s); ra.append(np.log(sau_thue(Nb, v, m, tt)))
    x = pd.Series(ra, index=ng); return x.groupby(x.index.strftime('%Y-%m')).mean()
def chay_1e():
    nl = doc('nhien_lieu_cpi_thang').set_index('ky'); tx, td = chi_so_thue(), chi_so_thue('diesel')
    for ng, cot in (('ecb', 'ecb_usd'), ('insee', 'insee_usd')):
        b = np.log(thang_brent(cot) * fx_t.reindex(thang_brent(cot).index)).diff() * 100
        for ten, y, tt in (('xang_dau', nl.nhien_lieu_mom_pct, tx * .85 + td * .15), ('xang', nl.xang_mom_pct, tx), ('diesel', nl.dau_diesel_mom_pct, td)):
            for mau_, den in (('chinh', '2025-12'), ('ca2026', '2026-10')):
                if ng == 'insee' and mau_ == 'chinh': continue
                X = tre(b, range(3)); X['thue'] = tt.diff() * 100; X = sm.add_constant(X); o = (X.index >= '2015-10') & (X.index <= den); yy = 100 * np.log(1 + y.reindex(X.index) / 100); m = hac(yy[o], X[o], 6); q = tong(m, ['b0', 'b1', 'b2'])
                ghi(f'1E_{ten}_{mau_}' + ('_insee' if ng == 'insee' else ''), q[0], 'co giãn: % giá bán lẻ / % Brent', 'theo tháng, số của Cục Thống kê, trễ 0–2 tháng, có biến thuế' + ('' if mau_ == 'chinh' else f'; Brent sau 5/2026 theo {ng.upper()}'), f'10/2015 – {den}, chỉ tháng có số', m.nobs, q[2], q[3], 'khoảng 95%', 2, 'brent', p=q[4], R2=m.rsquared, b0=m.params['b0'], b1=m.params['b1'], b2=m.params['b2'], he_so_thue=m.params['thue'])
                if mau_ == 'chinh':
                    ghi(f'1E_{ten}_pct', 10 * q[0], '% giá bán lẻ / +10% Brent', 'từ 1E, ở mức thuế và giá bình quân của mẫu (không quy về 2025)', f'10/2015 – {den}', m.nobs, 10 * q[2], 10 * q[3], 'khoảng 95%', 2, 'brent')
    a = doc('nhien_lieu_nam_2015_2020'); x, y = a.brent_binh_quan_doi_pct, a.xang_dau_trong_nuoc_doi_pct; b1 = np.polyfit(x, y, 1)[0]; r = y / x
    ghi('1E_nam', 10 * b1, '% giá bán lẻ / +10% Brent', 'bảng năm của Cục Thống kê: độ dốc qua 6 điểm', '2015–2020', 6, 10 * r.min(), 10 * r.max(), 'nhỏ nhất và lớn nhất của tỷ lệ từng năm', 2, 'brent', trung_vi_ti_le=10 * r.median(), ghi_chu='Các năm này thuế môi trường cũng đổi (5/2015, 1/2019), bảng không trừ.')
