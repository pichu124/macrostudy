"""Thẻ 2, phần còn lại: phép thử giả sạch, nhịp hằng tuần, USD/VND, thuế, 1/1/2027."""
from the2 import *
from scipy import stats

def bo_sung_brent():
    """Ngoài kế hoạch (xem phuong-phap-ghi-them.md): phép thử giả dùng Brent SAU ngày công bố; đường theo tuần riêng nhịp 7 ngày; kiểm lên/xuống ngay trong kỳ."""
    for sp in ('e5', 'ron95', 'diesel'):
        y, X, x = mau(sp); lb = brv_n
        def sau(t, n):                                             # Brent từ hôm trước ngày công bố tới n ngày sau: thông tin chưa ai biết
            a = lb[lb.index < t].iloc[-1]; b = lb[lb.index < t + pd.Timedelta(days=n)].iloc[-1]; return b - a
        for n in (7, 14):
            Xg = X.copy(); Xg['tuong_lai'] = [sau(t, n) for t in X.index]; m = hac(y, Xg); q = tong(m, ['tuong_lai']); tt = tong(m, ['b0', 'b1', 'b2'])[0]
            ghi(f'1B_{sp}_gia_sach_{n}ngay', q[0], 'đồng/đồng', f'phép thử giả sạch: Brent đổi trong {n} ngày SAU khi giá đã công bố', '6/2018–12/2025', m.nobs, q[2], q[3], 'khoảng 95%', 2, 'brent', p=q[4], ti_le_so_voi_that=q[0] / tt, loai='phep_thu_gia')
        z = KY[sp][KY[sp].giu].B.diff(); up, dn = z.clip(lower=0), z.clip(upper=0)
        Xa = sm.add_constant(pd.concat([tre(up, range(3)).add_prefix('len_'), tre(dn, range(3)).add_prefix('xuong_')], axis=1).loc[X.index]); ma = hac(y, Xa)
        w = np.array([1. if q == 'len_b0' else -1. if q == 'xuong_b0' else 0. for q in ma.model.exog_names]); t = ma.t_test(w); e, s = float(np.squeeze(t.effect)), float(np.squeeze(t.sd))
        ghi(f'1B_{sp}_len_tru_xuong_ngay', e, 'đồng/đồng', '1B, chênh lên trừ xuống, chỉ tính ngay trong kỳ', '6/2018–12/2025', ma.nobs, e - 1.96 * s, e + 1.96 * s, 'khoảng 95%', 2, 'brent', p=float(np.squeeze(t.pvalue)), loai='do_vung')
        n, b = tuan(sp); o = (n.index >= d('2023-12-03')) & (n.index <= d('2025-12-31')); m = hac(n.diff()[o], sm.add_constant(tre(b.diff(), range(7)))[o], 8)
        dk = DK['12/2026', 'xang95' if sp == 'ron95' else sp]
        for k in range(7):
            q = tong(m, [f'b{j}' for j in range(k + 1)]); tot = tong(m, [f'b{j}' for j in range(7)])[0]
            ghi(f'1D_{sp}_nhip7_tuan{k}', q[0], 'co giãn: % giá trước thuế / % Brent, cộng dồn', 'theo tuần, chỉ thời kỳ điều hành hằng tuần, trễ 0–6', '12/2023–12/2025', m.nobs, q[2], q[3], 'khoảng 95%', 2, 'brent', phan_cua_tuan6=q[0] / tot, pct_12_2026=10 * q[0], loai='duong_theo_tuan',
                ghi_chu='Tháng 12/2026 thuế trong giá bằng 0 nên % giá trước thuế cũng là % giá bán lẻ.')

# ---------- Q2: USD/VND ----------
def N_thang(sp):
    x = g[['ngay', CGIA[sp]]].dropna().set_index('ngay')[CGIA[sp]]; ng = pd.date_range('2018-05-01', '2026-06-03'); P = x.reindex(x.index.union(ng)).ffill().reindex(ng)
    N = pd.Series([truoc_thue(p, *thue(t, sp)[:3]) for t, p in P.items()], index=ng); return N.groupby(N.index.strftime('%Y-%m')).mean()
def chay_2(bn):
    bu = np.log(thang_brent('ecb_usd')[lambda s: s.index <= '2026-05']).diff(); f = np.log(fx_t[fx_t.index >= '2018-01']).diff()
    for sp in ('e5', 'ron95', 'diesel'):
        for ten in ('2025', '12/2026'):
            s = gia(f'1A_{sp}_pct_{ten}'); dk = DK[ten, 'xang95' if sp == 'ron95' else sp]; v, mm, tt, _ = thue('2025-06-01' if ten == '2025' else '2026-12-10', dk['sp']); v = .09 if ten == '2025' else v
            a = s['ty_trong_the_gioi'] * dk['T']; c = truoc_thue(dk['P'], v, mm, tt) * dk['T'] / dk['P']
            ghi(f'2A_{sp}_pct_{ten}', (a + c) / 2, '% giá bán lẻ / +1% USD/VND', 'công thức luật; cận thấp: chỉ giá thế giới tính bằng USD; cận cao: mọi khoản trước thuế đều theo USD', ten, 1, a, c, 'hai giả định', 2, 'usdvnd', dong_lit=(a + c) / 200 * dk['P'])
        n = np.log(N_thang(sp)).diff().iloc[1:]
        for mt, den in (('chinh', '2025-12'), ('ca2026', '2026-05')):
            X = pd.concat([tre(bu, range(3)).add_prefix('dau_'), tre(f, range(3)).add_prefix('tg_')], axis=1).reindex(n.index); o = (n.index >= '2018-07') & (n.index <= den); m = hac(n[o], sm.add_constant(X[o]), 6)
            db, tg = [f'dau_b{k}' for k in range(3)], [f'tg_b{k}' for k in range(3)]; qb, qt = tong(m, db), tong(m, tg); w = np.array([1. if q in tg else -1. if q in db else 0. for q in m.model.exog_names]); t = m.t_test(w); mde = 2.8 * qt[1]
            Nsh = gia(f'2A_{sp}_pct_2025')['khong_chac']['cao']; ct = gia(f'2A_{sp}_pct_2025')['gia_tri']
            ghi(f'2B_{sp}_{mt}', qt[0], 'co giãn: % giá trước thuế / % USD/VND', 'hồi quy tháng, Brent (USD) và tỷ giá tách riêng, trễ 0–2', f'7/2018 – {den}', m.nobs, qt[2], qt[3], 'khoảng 95%', 2, 'usdvnd', p_bang_0=qt[4], p_bang_he_so_brent=float(np.squeeze(t.pvalue)), he_so_brent=qb[0], muc_nho_nhat_phat_hien=mde, muc_theo_cong_thuc=ct / Nsh, phat_hien_duoc=bool(mde <= ct / Nsh))
        # 2C: khoảng 3 tháng tỷ giá đổi >= 3%, không chồng nhau
        F3 = (np.log(fx_t).diff(3)).loc['2018-08':'2026-05']; ds = []; con = F3[F3.abs() >= np.log(1.03)].copy()
        while len(con):
            k = con.abs().idxmax(); ds.append(k); i = F3.index.get_loc(k); con = con.drop([c for c in con.index if abs(F3.index.get_loc(c) - i) < 3])
        eb = tong(hac(n[(n.index >= '2018-07') & (n.index <= '2025-12')], sm.add_constant(tre(bu, range(3))).reindex(n.index)[(n.index >= '2018-07') & (n.index <= '2025-12')], 6), ['b0', 'b1', 'b2'])[0]
        lnN, lnB = n.cumsum(), bu.cumsum(); r = []
        for k in sorted(ds):
            i = lnN.index.get_loc(k)
            if i < 3: continue
            dn, db_, df = lnN.iloc[i] - lnN.iloc[i - 3], lnB[k] - lnB[lnN.index[i - 3]], F3[k]; r.append((dn - eb * db_) / df)
            ghi(f'2C_{sp}_{k}', r[-1], '% giá trước thuế không do Brent / % USD/VND', 'từng khoảng 3 tháng tỷ giá đổi ≥3%', f'{lnN.index[i - 3]} → {k}', 1, the=2, qh='usdvnd', ty_gia_doi_pct=100 * (np.exp(df) - 1), brent_doi_pct=100 * (np.exp(db_) - 1), gia_truoc_thue_doi_pct=100 * (np.exp(dn) - 1), loai='chi_tiet')
        ghi(f'2C_{sp}_trung_vi', np.median(r), '% / %', 'trung vị các khoảng', '2018–2026', len(r), min(r), max(r), 'nhỏ nhất và lớn nhất', 2, 'usdvnd')
        # 2D
        x = KY[sp].copy(); x['Bcd'] = x.Bu * fx_t['2018-06':'2025-12'].mean() / LIT; y1, X1, _ = mau(sp); y2, X2, _ = mau(sp, nguon={sp: x}, cotB='Bcd'); m1, m2 = hac(y1, X1), hac(y2, X2)
        ghi(f'2D_{sp}', np.sqrt(m1.ssr / m1.nobs) / np.sqrt(m2.ssr / m2.nobs), 'tỷ số sai số (Brent tính bằng đồng / tỷ giá cố định)', 'thi khớp trên mô hình 1B', '6/2018–12/2025', m1.nobs, the=2, qh='usdvnd', aic_dong=m1.aic, aic_ty_gia_co_dinh=m2.aic, ghi_chu='Dưới 1 là tính theo đồng khớp hơn. AIC chênh dưới 2 coi như hòa.')
    # tỷ giá đã đổi bao nhiêu, để thấy vì sao khó đo
    ghi('2_do_lech_ty_gia_thang', 100 * f['2018-07':'2025-12'].std(), '%/tháng', 'độ lệch chuẩn mức đổi tháng của USD/VND', '7/2018–12/2025', 90, the=2, qh='usdvnd', do_lech_brent_thang=100 * bu['2018-07':'2025-12'].std())

# ---------- Q3: thuế ----------
def f_thue(N, th): return sau_thue(N, *th[:3])
KH = [  # các kỳ chỉ đổi thuế
    ('2019-01-01', dict(e5=(None, None), ron95=(None, None), diesel=(None, None))), ('2023-01-01', None), ('2025-07-01', None), ('2026-07-01', None), ('2026-11-01', None)]
def gia_lvn():
    r = {}
    for l in open(GOC + 'van-ban/lvn_bangia_chuoi.txt').read().splitlines()[2:]:
        p = [q.strip() for q in l.split('|')]; dd = p[0].split()[-1]; k = '-'.join(dd.split('/')[::-1]); r[k if not p[0].startswith('15:') else k + 'c'] = dict(ron95=int(p[1]), e5=int(p[2]), diesel=int(p[3]), e10=int(p[4]))
    return r
def thanh_pham_2412():
    """Giá thành phẩm thế giới in trong thông báo 24/12/2026, USD/thùng."""
    t = open(GOC + 'tai-ve/moit/moit_2412.txt').read(); f = lambda q: float(re.search(r'([\d,]+) USD/thùng ' + q, t).group(1).replace(',', '.'))
    return dict(e5=f('xăng RON92'), e10=f('xăng RON95'), diesel=f('dầu điêzen 0,05S'))
def theo_so_bo():
    """Kỳ 1/11/2026: phần thuế và giá tính thuế do chính Bộ Công Thương nêu (29/10) đặt cạnh mức giá đổi (31/10)."""
    a, b = open(GOC + 'tai-ve/moit/moit_2910.txt').read(), open(GOC + 'tai-ve/moit/moit_3110.txt').read(); so = lambda m: int(m.replace('.', ''))
    m = re.search(r'Giá tính thuế tiêu thụ đặc biệt đối với xăng E10RON95-III là ([\d.]+) đồng/lít', a); goc = so(m.group(1)); m = re.search(r'E10RON95-III là ([\d.]+) đồng, thấp hơn xăng E5RON92 là ([\d.]+) đồng/lít', a); t10 = so(m.group(1)); t5 = t10 + so(m.group(2))
    g5 = re.search(r'Xăng E5RON92: không cao hơn ([\d.]+) đồng/lít \(giảm ([\d.]+) đồng', b); g10 = re.search(r'Xăng E10RON95-III: không cao hơn ([\d.]+) đồng/lít \(giảm ([\d.]+) đồng', b)
    for sp, th, gg in (('e5', t5, g5), ('e10', t10, g10)): ghi(f'3B_2026-11-01_{sp}_theo_so_bo', so(gg.group(2)) / th, 'lần (giá đổi thật / phần thuế Bộ nêu)', 'đối chiếu hai thông báo của Bộ Công Thương, 29/10 và 31/10', '2026-11-01', 1, the=2, qh='thue', doi_that=-so(gg.group(2)), phan_thue_bo_neu=th, loai='giai_thich', ghi_chu='Cùng một cơ quan tính cả hai số; xác nhận công thức, không phải phép đo độc lập.')
    ghi('3B_2026-11-01_e10_phan_khong_tinh_ttdb_theo_bo', so(g10.group(1)) - goc, 'đồng/lít', 'giá trần sau khi bỏ thuế trừ giá tính thuế Bộ nêu', '2026-11-01', 1, the=2, qh='thue', gia_tinh_thue=goc, loai='giai_thich')
def chay_3(bn):
    theo_so_bo()
    lv = gia_lvn(); bc = {e['id']: e for e in json.load(open(GOC + 'bang-chung.json'))}
    # 3B: kỳ chỉ đổi thuế
    for t in CHI_THUE:
        ten = str(t.date()); hom_truoc = t - pd.Timedelta(days=1); sps = ('e5', 'e10', 'diesel') if t.year == 2026 else ('e5', 'ron95', 'diesel')
        for sp in sps:
            if ten == '2026-07-01':
                P0 = g.set_index('ngay').loc[d('2026-06-25'), CGIA[sp]]; q = bc['x48']['khang_dinh']; dl = {'e5': 1426, 'e10': 1287}.get(sp)
                if sp == 'diesel': P1 = P0 + (lv['2026-07-01']['diesel'] - lv['2026-06-25']['diesel'])
                else:
                    assert f'{dl:,}'.replace(',', '.') in q; P1 = P0 + dl
                nguon = 'mức tăng chỉ thấy ở tóm tắt; bảng giá đã mở (làm tròn) khớp trong 10 đồng'
            else:
                x = g.set_index('ngay')[CGIA[sp]]; P1 = x.get(t); P0 = x[x.index < t].dropna().iloc[-1]; nguon = ''
                if P1 is None or not np.isfinite(P1): continue
            a, b = thue(hom_truoc, sp), thue(t, sp); N0 = truoc_thue(P0, *a[:3]); ly = f_thue(N0, b) - P0; that = P1 - P0
            ghi(f'3B_{ten}_{sp}', that / ly if abs(ly) > 1 else None, 'lần (giá đổi thật / theo luật)', 'kỳ chỉ đổi thuế, 0 giờ', ten, 1, the=2, qh='thue', gia_truoc=P0, gia_sau=P1, doi_that=that, doi_theo_luat=ly, ghi_chu=nguon + (' KHÔNG phải kỳ chỉ đổi thuế: giá thế giới vừa giảm mạnh, xem 3D.' if ten == '2019-01-01' else ''))
            if ten in ('2026-07-01', '2026-11-01') and sp != 'diesel':
                s = max(a[2], b[2]); Psau = min(P0, P1); goc = abs(that) / s
                ghi(f'3B_{ten}_{sp}_phan_khong_tinh_ttdb', Psau - goc, 'đồng/lít', 'giá không thuế trừ giá tính thuế suy ngược (mức đổi / thuế suất)', ten, 1, the=2, qh='thue', kieu='', gia_tinh_thue=goc, loai='giai_thich')
    # 3C: diesel làm nhóm so sánh
    for ten in ('2026-07-01', '2026-11-01'):
        dd = gia(f'3B_{ten}_diesel')
        for sp in ('e5', 'e10'):
            q = gia(f'3B_{ten}_{sp}'); ghi(f'3C_{ten}_{sp}', (q['doi_that'] - dd['doi_that']) / q['doi_theo_luat'], 'lần', 'xăng trừ diesel (diesel không chịu thuế tiêu thụ đặc biệt)', ten, 1, the=2, qh='thue', diesel_doi=dd['doi_that'])
    # 3D: kỳ lẫn giá thế giới
    for ten in ('2019-01-01', '2022-04-01', '2022-07-11', '2026-03-26'):
        t = d(ten)
        for sp in ('e5', 'ron95', 'diesel'):
            x = KY[sp]; k = x.loc[t]; tr = x[x.index < t].iloc[-1]; y, X, _ = mau(sp); m = bn[sp]['m']; bb = x.B
            i = x.index.get_loc(t); dB = [bb.iloc[i - j] - bb.iloc[i - j - 1] for j in range(3)]
            du = m.params['const'] + sum(m.params[f'b{j}'] * dB[j] for j in range(3)); N0, N1 = tr.N, tr.N + du; a, b = (tr.v, tr.m, tr.s), (k.v, k.m, k.s)
            ly = f_thue(N1, b) - f_thue(N1, a); brent = f_thue(N1, a) - tr.P; sai = np.sqrt(m.ssr / m.df_resid) * (1 + b[0]) * (1 + b[2])
            r = (k.P - tr.P - brent) / ly
            ghi(f'3D_{ten}_{sp}', r, 'lần (phần không do Brent / theo luật)', 'trừ phần do Brent theo 1B', ten, 1, r - 1.96 * sai / abs(ly), r + 1.96 * sai / abs(ly), 'khoảng 95% từ sai số dự báo của 1B', 2, 'thue', doi_that=k.P - tr.P, do_brent=brent, theo_luat=ly,
                ghi_chu='Cùng lúc ngừng chi quỹ bình ổn 3.000 đồng/lít (chỉ thấy tóm tắt) và giá thành phẩm đổi mạnh: không tách được.' if ten == '2026-03-26' else '')
    # 3D: hồi quy chung
    for sp in ('e5', 'ron95', 'diesel'):
        x = KY[sp]; x = x[x.giu].copy(); tax = [np.nan] + [f_thue(x.N.iloc[i - 1], tuple(x.iloc[i][['v', 'm', 's']])) - x.P.iloc[i - 1] for i in range(1, len(x))]; x['tax'] = tax
        X = sm.add_constant(tre(x.B.diff(), range(3)).mul(x['T'], axis=0)); X['tax'] = x.tax; o = (x.index >= d('2018-06-01')) & (x.index <= d('2025-12-31'))
        for ten, oo in (('chinh', o), ('bo_1_1_2019', o & (x.index != d('2019-01-01'))), ('ca2026', (x.index >= d('2018-06-01')) & (x.index <= d('2026-06-04')))):
            m = hac(x.P.diff()[oo], X[oo]); q = tong(m, ['tax'])
            ghi(f'3D_hoiquy_{sp}_{ten}', q[0], 'lần (1 = truyền trọn)', 'hồi quy mọi kỳ: ΔP theo Brent và mức thuế tính sẵn', '6/2018 – ' + ('4/6/2026' if ten == 'ca2026' else '12/2025'), m.nobs, q[2], q[3], 'khoảng 95%', 2, 'thue', p_bang_1=float(np.squeeze(m.t_test(np.array([1. if c == 'tax' else 0 for c in m.model.exog_names]), ).pvalue)) if False else 2 * (1 - stats.norm.cdf(abs(q[0] - 1) / q[1])), so_ky_doi_thue=int((X[oo].tax.abs() > 1).sum()), tong_brent=tong(m, ['b0', 'b1', 'b2'])[0])
    # 3A + 1/1/2027
    P0 = lv['2026-12-24']; c0 = np.mean([gia(f'3B_{t}_{sp}_phan_khong_tinh_ttdb')['gia_tri'] for t in ('2026-07-01', '2026-11-01') for sp in ('e5', 'e10')])
    ghi('3A_phan_khong_tinh_ttdb', c0, 'đồng/lít', 'bình quân 4 lần đo 1/7 và 1/11/2026', '2026', 4, the=2, qh='thue', loai='giai_thich', ghi_chu='Phần giá có vẻ không nằm trong giá tính thuế tiêu thụ đặc biệt. Bốn lần đo là tự suy. Riêng E10 kỳ 1/11/2026 thì khớp với giá tính thuế Bộ Công Thương nêu (3B_2026-11-01_e10_phan_khong_tinh_ttdb_theo_bo).')
    P1 = {}; TP = thanh_pham_2412(); tg = fx_t.iloc[-1]      # đồng/USD của tháng gần nhất có trong chuỗi
    for sp in ('e5', 'e10', 'diesel'):
        P = P0[sp]; e = CON[sp]; mh, vh = thue('2027-01-01', sp)[1], .10; Wcu = P - gia(f"1A_{dict(e10='ron95').get(sp, sp)}_chi_phi_khac")['gia_tri']; W = TP[sp] * tg / LIT; nk = .07 if sp == 'diesel' else .10   # W: giá thành phẩm trong thông báo 24/12; Wcu: cách cũ, đã lẫn thuế nhập khẩu trong chi phí
        ghi(f'3A_{sp}_gia_goc', P, 'đồng/lít', 'giá trần từ 15h ngày 24/12/2026, bảng giá đã mở, làm tròn', '24/12/2026', 1, the=2, qh='thue', kieu='')
        G = dict(het_han=(P + mh) * (1 + vh), het_han_cong_nhap_khau_toi_da=(P + mh + nk * W * (1 - e)) * (1 + vh), phuong_an_1=P * 1.1, phuong_an_2=(P + (1000 * (1 - e) if sp != 'diesel' else 0)) * 1.1)
        for k, v in G.items():
            P1[sp, k] = v; ghi(f'3A_2027_{sp}_{k}', v - P, 'đồng/lít', {'het_han': 'mọi ưu đãi hết hạn: VAT 10%, thuế môi trường mức 2018, thuế nhập khẩu coi như 0', 'het_han_cong_nhap_khau_toi_da': 'như trên, cộng thuế nhập khẩu tính trọn mức MFN trên giá thành phẩm 24/12, chưa kể cước và phụ phí', 'phuong_an_1': 'phương án 1 của Bộ Tài chính, đề xuất (x61): chỉ VAT 10%', 'phuong_an_2': 'phương án 2, đề xuất (x62): VAT 10%, thuế môi trường xăng 1.000 đồng'}[k], '1/1/2027, giá thế giới đứng yên', 1, the=2, qh='thue', pct=100 * (v / P - 1), gia_moi=v)
        # từng thuế một, ở giá hiện nay
        ghi(f'3A_{sp}_moi_truong_goc', mh * 1.1, 'đồng/lít', 'thuế môi trường 0 → mức 2018, gồm VAT 10%', '1/2027', 1, the=2, qh='thue'); ghi(f'3A_{sp}_vat10', P * .10, 'đồng/lít', 'VAT 0 → 10%, thuế môi trường bằng 0', '1/2027', 1, the=2, qh='thue')
        ghi(f'3A_{sp}_nhap_khau_toi_da', nk * W * (1 - e) * 1.1, 'đồng/lít', 'thuế nhập khẩu 0 → trọn mức MFN trên giá thành phẩm trong thông báo 24/12, gồm VAT; chưa kể cước và phụ phí', '1/2027', 1, 0, nk * W * (1 - e) * 1.1, 'từ 0 tới mức MFN', 2, 'thue', gia_thanh_pham_usd_thung=TP[sp], ty_gia=tg, cach_cu=nk * Wcu * (1 - e) * 1.1)
        # thêm 25/12/2026 (mục 30): giá 24/12 nếu ba loại thuế trong nước vẫn như đầu 2026, chưa kể thuế nhập khẩu
        P26 = sau_thue(truoc_thue(P, *thue('2026-12-24', sp)[:3]), *thue('2026-03-01', sp)[:3]); g26 = g.set_index('ngay')[CGIA[sp]].get(pd.Timestamp('2026-02-26'), np.nan)
        ghi(f'3A_{sp}_neu_thue_dau_2026', P26, 'đồng/lít', 'giá trần 24/12/2026 nếu thuế môi trường, tiêu thụ đặc biệt, giá trị gia tăng vẫn như đầu 2026', '24/12/2026', 1, the=2, qh='thue', gia_that=P, gia_26_2_2026=None if pd.isna(g26) else float(g26), ghi_chu='Phép tính giả định. Chưa kể thuế nhập khẩu, nên là mức thấp.')
        if sp != 'diesel':
            s = {'e5': .08, 'e10': .07}[sp]; ghi(f'3A_{sp}_ttdb', s * (P - c0) * 1.1, 'đồng/lít', f'thuế tiêu thụ đặc biệt 0 → {int(s * 100)}% (hết hạn 31/3/2027), gồm VAT 10%', '1/4/2027', 1, s * (P - c0), s * P * 1.1, 'không VAT; tính trên cả giá', 2, 'thue')
        for nghin in (1000,): ghi(f'3A_{sp}_moi_1000_moi_truong', nghin * (1 - e) * 1.1, 'đồng/lít', 'mỗi 1.000 đồng thuế môi trường, khi VAT 10%', 'mọi lúc', 1, the=2, qh='thue', khi_vat_8=nghin * (1 - e) * 1.08)
    ghi('3A_doi_chieu_btc_1080', 1080 / 1000, 'lần', 'Bộ Tài chính tính giảm 1.000 đồng thuế thì giá giảm khoảng 1.080 đồng', '3/2026', 1, the=2, qh='thue', theo_cong_thuc_ron95=1.08)
    return P1
