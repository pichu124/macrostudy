"""Ước lượng cho thẻ 4 và 5. Chỉ đọc du-lieu/. Ghi ket-qua.json. Chạy lại: python3 tinh/2_uoc_luong.py"""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
B = Path(__file__).resolve().parent.parent; O = B/'du-lieu'; SO = []
def ghi(id, v, dv, cach, ky, n=None, kc=None, note=None):
    x = {'id': id, 'gia_tri': None if v is None else round(float(v), 4), 'don_vi': dv, 'cach': cach, 'ky': ky, 'n': n,
         'khong_chac': None if kc is None else {'thap': round(float(kc[0]), 4), 'cao': round(float(kc[1]), 4), 'kieu': kc[2]}, 'dung_ket_noi': False}
    if note: x['ghi_chu'] = note
    SO.append(x)
def ols(y, X, L=None, w=None):
    """L=None: sai số vững kiểu HC1; L=k: Newey-West k trễ. Trả b, V."""
    y = np.asarray(y, float); X = np.asarray(X, float); n, k = X.shape
    XtX = np.linalg.inv(X.T@X); b = XtX@X.T@y; u = (y-X@b)[:, None]*X; S = u.T@u
    for l in range(1, (L or 0)+1): G = u[l:].T@u[:-l]; S += (1-l/(L+1))*(G+G.T)
    return b, XtX@S@XtX*n/(n-k), n-k
def ci(b, s, df, nd=0.95): t = stats.t.ppf(.5+nd/2, df); return (b-t*s, b+t*s, '95%')
C = lambda *a: np.column_stack([np.ones(len(a[0])), *a])
quy = pd.read_csv(O/'quy_my.csv'); quy['quy'] = pd.PeriodIndex(quy.quy, freq='Q'); quy = quy.set_index('quy')
D = pd.DataFrame({'i': quy.ls_fed, 'pi': quy.pce_loi_4q, 'u': quy.that_nghiep-quy.that_nghiep_binh_thuong}); D['i1'] = D.i.shift(1)
for c in 'i pi u'.split(): D['d'+c] = D[c]-D[c].shift(4)
D['i4'] = D.i.shift(4); DAY = 0.25
GD = {'truoc': ('1987Q3', '2008Q3'), 'sau': ('2009Q1', '2026Q2'), 'gop': ('1987Q3', '2026Q2')}
def mau(g, cach, bo=True):
    d = D[GD[g][0]:GD[g][1]].dropna().copy()
    if bo and g != 'truoc':
        k = d.i >= DAY
        if cach == 'A': k &= d.i1 >= DAY
        if cach == 'C': k &= d.i4 >= DAY
        d = d[k]
    return d
def A(d):
    b, V, df = ols(d.i, C(d.i1, d.pi, d.u), 4); r = b[1]; out = {'rho': (r, V[1, 1]**.5, df)}
    for j, t in ((2, 'pi'), (3, 'u')):
        g = np.zeros(4); g[j] = 1/(1-r); g[1] = b[j]/(1-r)**2; out[t] = (b[j]/(1-r), (g@V@g)**.5, df)
    out['b'] = b; return out
def BB(d): b, V, df = ols(d.i, C(d.pi, d.u), 8); return {'pi': (b[1], V[1, 1]**.5, df), 'u': (b[2], V[2, 2]**.5, df)}
def CC(d): b, V, df = ols(d.di, C(d.dpi, d.du), 8); return {'pi': (b[1], V[1, 1]**.5, df), 'u': (b[2], V[2, 2]**.5, df)}
F = {'A': A, 'B': BB, 'C': CC}; TEN = {'pi': ('lam_phat', 'điểm lãi suất Fed / +1 điểm lạm phát lõi'), 'u': ('that_nghiep', 'điểm lãi suất Fed / +1 điểm thất nghiệp')}
MO = {'A': 'hồi quy quý có quán tính, tác động khi đã chỉnh xong', 'B': 'hồi quy quý không quán tính', 'C': 'thay đổi 4 quý theo thay đổi 4 quý'}
for bo in (True, False):
    for g in GD:
        if not bo and g == 'truoc': continue
        for c in F:
            d = mau(g, c, bo); r = F[c](d); s = '' if bo else '_ca_day'
            ky = f'{d.index[0]}–{d.index[-1]}' + ('' if not bo or g == 'truoc' else ', bỏ quý chạm đáy')
            for t in ('pi', 'u'): ghi(f'4{c}_{TEN[t][0]}_{g}{s}', r[t][0], TEN[t][1], MO[c], ky, len(d), ci(*r[t]))
            if c == 'A':
                rho = r['rho']; hi = lambda x: np.log(.5)/np.log(x) if 0 < x < 1 else np.inf
                k = ci(*rho); ghi(f'4A_quan_tinh_{g}{s}', rho[0], 'phần lãi suất quý trước giữ lại', MO[c], ky, len(d), k)
                ghi(f'4A_nua_duong_{g}{s}', hi(rho[0]), 'quý', 'ln(0,5)/ln(quán tính)', ky, len(d), (hi(k[0]), min(hi(k[1]), 999), '95% của quán tính; 999 nghĩa là không có chặn trên'))
# dịch vòng
for g in ('truoc', 'gop'):
    base = D[GD[g][0]:GD[g][1]].dropna(); 
    for c in 'AC':
        for t in ('pi', 'u'):
            that = F[c](mau(g, c))[t][0]; v = []
            for k in range(20, len(base)-19):
                x = base.copy(); x[t] = np.roll(base[t].values, k); x['d'+t] = np.roll(base['d'+t].values, k)
                if g == 'gop': x = x[(x.i >= DAY) & ((x.i1 if c == 'A' else x.i4) >= DAY)]
                v.append(F[c](x)[t][0])
            v = np.array(v); lo, hi_ = np.percentile(v, [2.5, 97.5]); 
            ghi(f'4_gia_dich_vong_{c}_{TEN[t][0]}_{g}', np.median(v), TEN[t][1], 'chuỗi nguyên nhân dịch vòng 20 quý trở lên; trung vị', f'{GD[g][0]}–{GD[g][1]}', len(v), (lo, hi_, '95% các lần dịch'), f'hệ số thật {that:.2f}, {"ngoài" if that < lo or that > hi_ else "TRONG"} khoảng; tỷ lệ dịch vòng mạnh bằng hoặc hơn: {np.mean(np.abs(v) >= abs(that)):.3f}')
# ngoài mẫu
D['di4'] = D.i.shift(-4)-D.i; rows = []
al = D['1987Q3':].dropna(subset=['i', 'pi', 'u'])
for t in al.index[al.index >= pd.Period('2000Q1')]:
    if pd.isna(D.di4.get(t)): continue
    h = al[al.index <= t-4].dropna(subset=['di4']); b, _, _ = ols(h.di4, C(h.i, h.pi, h.u)); z = al.loc[t]
    p = max(z.i+b@[1, z.i, z.pi, z.u], 0.125); rows.append((t, z.i, D.i[t+4], p))
R = pd.DataFrame(rows, columns=['quy', 'i', 'that', 'doan']).set_index('quy'); R.to_csv(O/'ra_ngoai_mau_fed.csv')
for ten, a, b in (('tat_ca', '2000Q1', '2025Q2'), ('truoc_2009', '2000Q1', '2007Q4'), ('2008_2021', '2008Q1', '2020Q4'), ('tu_2021', '2021Q1', '2025Q2')):
    r = R[a:b]; e1 = np.sqrt(np.mean((r.doan-r.that)**2)); e0 = np.sqrt(np.mean((r.i-r.that)**2))
    ghi(f'4_ngoai_mau_{ten}', e1/e0, 'lần sai số của câu "giữ nguyên"', 'đoán lãi suất 4 quý sau, chỉ dùng số tới lúc đó (số đã sửa)', f'gốc đoán {a}–{b}', len(r), None, f'sai số mô hình {e1:.2f} điểm, giữ nguyên {e0:.2f} điểm')
for t in ('2021Q1', '2021Q4'): ghi(f'4_ngoai_mau_goc_{t}', R.doan[t], '%', 'lãi suất 4 quý sau theo mô hình', t, 1, None, f'lúc đó {R.i[t]:.2f}, thật sau 4 quý {R.that[t]:.2f}')
# Taylor đặt sẵn
def tay(r, p, u, us, k): return r+p+.5*(p-2)+k*(us-u)
for t in ('2009Q3', '2021Q2', '2021Q4', '2022Q4', '2026Q2'):
    z = quy.loc[t]
    for rn, r in (('r2', 2.0), ('r14', 1.4)):
        for kn, k in (('goc', 1), ('nang_viec_lam', 2)):
            ghi(f'4T_{t}_{rn}_{kn}', tay(r, z.pce_loi_4q, z.that_nghiep, z.that_nghiep_binh_thuong, k), '%', f'công thức kiểu Taylor, lãi suất thực trung tính {r}, hệ số thất nghiệp {k}', t, 1, None, f'lãi suất thật {z.ls_fed:.2f}; lạm phát lõi {z.pce_loi_4q:.2f}; thất nghiệp {z.that_nghiep:.2f}, bình thường {z.that_nghiep_binh_thuong:.2f}')
for rn, r in (('r2', 2.0), ('r14', 1.4)):
    for kn, k in (('goc', 1), ('nang_viec_lam', 2)): ghi(f'4T_2026Q4_{rn}_{kn}', tay(r, 3.3, 4.1, 4.2, k), '%', f'công thức kiểu Taylor, số dự báo trung vị của Fed 9/12/2026, lãi suất thực trung tính {r}, hệ số thất nghiệp {k}', '2026Q4', 1, None, 'giữa biên độ thật 4,125')
# lạm phát lõi vượt 3% trước lần tăng đầu bao lâu
p = pd.read_csv(O/'pce_thang.csv').set_index('thang'); y = (p[['pce_loi', 'pce']].pct_change(12)*100).dropna(); y.to_csv(O/'ra_pce_yoy.csv')
a = [t for t in y.index if t >= '2021-01' and y.pce_loi[t] > 2.5][0]
ghi('4_thang_loi_vuot_2_5_nam_2021', (2022-int(a[:4]))*12+3-int(a[5:]), 'tháng', f'từ {a} (PCE lõi 12 tháng trên 2,5%) tới 3/2022 (lần tăng đầu)', '2021–2022', 1)
for t in ('2020-10', '2021-12', '2022-03', '2025-10', '2026-01', '2026-03', '2026-06', '2026-08', '2026-10'):
    ghi(f'4_pce_loi_{t}', y.pce_loi[t], '% so với 12 tháng trước', 'BEA', t, 1); ghi(f'4_pce_{t}', y.pce[t], '% so với 12 tháng trước', 'BEA', t, 1)

# ---------- THẺ 5
N = pd.read_csv(O/'ngay.csv', index_col=0); ap = np.log(N.usd_rong.dropna())*100; af = np.log(N.usd_nuoc_giau.dropna())*100
def lui(s, t, k):
    """giá trị phiên thứ k tính từ phiên ngày t (k=0 là đúng ngày t)"""
    j = s.index.get_indexer([t])[0]
    return np.nan if j < 0 or j+k < 0 or j+k >= len(s) else s.iloc[j+k]
hop = list(pd.read_csv(O/'ngay_hop_fed.csv').ngay); y2 = N.my_2y.dropna(); e2 = N.euro_2y.dropna()
def hang(t):
    ea = e2[e2.index <= t]; eb = e2[e2.index > t]
    return dict(ngay=t, x=lui(y2, t, 0)-lui(y2, t, -1), y=lui(ap, t, 1)-lui(ap, t, 0), yg=lui(af, t, 1)-lui(af, t, 0), truoc=lui(ap, t, -1)-lui(ap, t, -2), xe=(eb.iloc[0]-ea.iloc[-1]) if len(ea) and len(eb) and ea.index[-1] == t else np.nan)
E = pd.DataFrame([hang(t) for t in hop]).set_index('ngay'); E.to_csv(O/'ra_ngay_hop.csv')
def don(d, y, x):
    d = d[[y, x]].dropna(); b, V, df = ols(d[y], C(d[x])); return b[1], V[1, 1]**.5, df, len(d), np.corrcoef(d[y], d[x])[0, 1]**2
def huber(d, y, x, c=1.345):
    d = d[[y, x]].dropna(); X = C(d[x]); Y = d[y].values; b = ols(Y, X)[0]
    for _ in range(100):
        u = Y-X@b; s = np.median(np.abs(u-np.median(u)))/.6745; w = np.minimum(1, c/np.maximum(np.abs(u)/s, 1e-9)); b1 = np.linalg.solve(X.T@(w[:, None]*X), X.T@(w*Y))
        if np.allclose(b, b1, atol=1e-9): break
        b = b1
    psi = np.clip(u/s, -c, c)*s; dp = np.mean(np.abs(u/s) <= c); n, k = X.shape; Q = np.linalg.inv(X.T@X); V = Q@((psi[:, None]*X).T@(psi[:, None]*X))@Q/dp**2*n/(n-k)
    return b[1], V[1, 1]**.5, n-k, n, np.nan
DV = '% USD rộng / +1 điểm lãi suất'
def ghi_e(id, r, cach, ky, dv=DV): ghi(id, r[0], dv, cach, ky, r[3], ci(*r[:3]), f'p={2*stats.t.sf(abs(r[0]/r[1]), r[2]):.4f}; R2={r[4]:.2f}')
thuong = E[~((E.index >= '2008-08') & (E.index < '2009-07')) & ~E.index.str.startswith('2020')]
E['xd'] = E.x-E.xe; ky = '1/2006–12/2026'
ghi_e('5E_chinh', don(E, 'y', 'x'), 'ngày họp Fed, OLS, lợi suất 2 năm Mỹ', ky)
ghi_e('5E2_bo_khung_hoang', don(thuong, 'y', 'x'), 'như E, bỏ 8/2008–6/2009 và 2020', ky)
ghi_e('5E3_huber', huber(E, 'y', 'x'), 'như E, hồi quy Huber', ky)
ghi_e('5E4_chenh_lech_euro', don(E, 'y', 'xd'), 'như E, trừ thay đổi lợi suất 2 năm euro', ky)
ghi_e('5E5_nuoc_giau', don(E, 'yg', 'x'), 'như E, chỉ số các nước giàu', ky, '% USD so với nước giàu / +1 điểm lãi suất')
for t, a, b in (('2006_2014', '2006', '2015'), ('2015_2021', '2015', '2022'), ('2022_2026', '2022', '2027')): ghi_e(f'5E_{t}', don(E[(E.index >= a) & (E.index < b)], 'y', 'x'), 'ngày họp Fed, OLS', t.replace('_', '–'))
ghi_e('5_gia_truoc_hop', don(E, 'truoc', 'x'), 'USD trước ngày họp theo lợi suất ngày họp; phải bằng 0', ky)
nt = [t for t in y2.index if t >= '2006' and t not in hop and pd.Timestamp(t).dayofweek in (1, 2)]; NT = pd.DataFrame([hang(t) for t in nt]).set_index('ngay')
ghi_e('5_ngay_thuong', don(NT, 'y', 'x'), 'như E, thứ Ba và thứ Tư không họp; chỉ để so', ky)
ghi_e('5_ngay_thuong_2025_2026', don(NT[NT.index >= '2025'], 'y', 'x'), 'như trên', '2025–12/2026')
# tháng
N.index = pd.to_datetime(N.index); g = N[['usd_rong', 'my_2y', 'euro_2y']].dropna(); g = g[g.index < '2026-12-01']
def bang(s): return pd.DataFrame({'y': 100*np.log(s.usd_rong).diff(), 'cl': s.my_2y-s.euro_2y, 'x': (s.my_2y-s.euro_2y).diff(), 'xmy': s.my_2y.diff()})
M = bang(g.groupby(g.index.to_period('M')).last()).dropna(); M2 = bang(g.groupby(g.index.to_period('M')).mean()).dropna()
M.to_csv(O/'ra_thang.csv')
def nw(d, y, x, L): d = d[[y, x]].dropna(); b, V, df = ols(d[y], C(d[x]), L); return b[1], V[1, 1]**.5, df, len(d), np.corrcoef(d[y], d[x])[0, 1]**2
kM = f'{M.index[0]}–{M.index[-1]}'
ghi_e('5M_chinh', nw(M, 'y', 'x', 3), 'thay đổi trong tháng, chênh lệch 2 năm Mỹ − euro', kM)
ghi_e('5M2_binh_quan', nw(M2, 'y', 'x', 3), 'như M, số bình quân tháng', kM)
ls = pd.read_csv(O/'ls_3_thang.csv').set_index('thang'); w = pd.read_csv(O/'ty_trong_usd_2016.csv').set_index('ma').ty_trong_2016.drop('VNM'); r3 = ls[['USA', *w.index]].dropna(); ngoai = r3[w.index]@(w/w.sum())
X3 = pd.DataFrame({'cl': r3.USA-ngoai}); X3.index = pd.PeriodIndex(X3.index, freq='M'); X3['x'] = X3.cl.diff(); X3['y'] = M2.y; X3 = X3.dropna(); X3.to_csv(O/'ra_thang_3m.csv')
ghi_e('5M3_ro_10_nen_kinh_te', nw(X3, 'y', 'x', 3), 'như M2, lãi suất 3 tháng so với rổ 10 nền kinh tế', f'{X3.index[0]}–{X3.index[-1]}')
M4 = pd.DataFrame({'y': M.y.rolling(12).sum(), 'x': M.x.rolling(12).sum()}).dropna(); ghi_e('5M4_12_thang', nw(M4, 'y', 'x', 12), 'thay đổi 12 tháng, chồng nhau', f'{M4.index[0]}–{M4.index[-1]}')
for t, a, b in (('2006_2014', '2006-01', '2014-12'), ('2015_2021', '2015-01', '2021-12'), ('2022_2024', '2022-01', '2024-12'), ('2025_2026', '2025-01', '2026-11')):
    ghi_e(f'5M_{t}', nw(M[a:b], 'y', 'x', 3), 'như M', t.replace('_', '–')); ghi_e(f'5M2_{t}', nw(M2[a:b], 'y', 'x', 3), 'như M2', t.replace('_', '–'))
z = M.copy(); z['sau'] = z.x.shift(-1); z = z.dropna(); b, V, df = ols(z.y, C(z.x, z.sau), 3); ghi_e('5_gia_thang_sau', (b[2], V[2, 2]**.5, df, len(z), np.nan), 'hệ số của thay đổi chênh lệch tháng sau; phải bằng 0', kM)
for t, d in (('tat_ca', M), ('tu_2025', M['2025-01':])):
    k = d[d.x.abs() >= .1]; ghi(f'5_cung_chieu_{t}', 100*np.mean(np.sign(k.x) == np.sign(k.y)), '% số tháng', 'tháng chênh lệch đổi từ 0,1 điểm', f'{d.index[0]}–{d.index[-1]}', len(k))
h = M[:'2021-12']; b, _, _ = ols(h.y, C(h.x), 3); r = M['2022-01':]; p = b[0]+b[1]*r.x; e1 = np.sqrt(np.mean((r.y-p)**2)); e0 = np.sqrt(np.mean(r.y**2))
ghi('5_ngoai_mau', e1/e0, 'lần sai số của câu "USD đứng yên"', 'ước tới 12/2021, đoán từng tháng 2022–11/2026 khi đã biết chênh lệch', '2022-01–2026-11', len(r), None, f'cộng dồn đoán {p.sum():.1f}%, thật {r.y.sum():.1f}%')
# kể lại
def doi(a, b, id, ky):
    s = N.loc[a:b]; f = lambda c: s[c].dropna().iloc[-1]-s[c].dropna().iloc[0]
    q = s[['usd_rong', 'my_2y', 'euro_2y']].dropna(); u = s.usd_rong.dropna(); g = lambda i: str(i)[:10]
    ghi(f'5K_{id}_usd', 100*(u.iloc[-1]/u.iloc[0]-1), '%', f'USD rộng, {g(u.index[0])} tới {g(u.index[-1])}', ky, len(u)); ghi(f'5K_{id}_2y', f('my_2y'), 'điểm', 'lợi suất 2 năm Mỹ', ky); ghi(f'5K_{id}_10y', f('my_10y'), 'điểm', 'lợi suất 10 năm Mỹ', ky)
    cl = q.my_2y-q.euro_2y; ghi(f'5K_{id}_chenh_lech', cl.iloc[-1]-cl.iloc[0], 'điểm', f'chênh lệch 2 năm Mỹ − euro, {g(cl.index[0])} tới {g(cl.index[-1])}', ky)
doi('2025-04-01', '2025-04-30', '4_2025', '1–30/4/2025'); doi('2025-04-04', '2025-04-11', '4_11_4_2025', '4–11/4/2025'); doi('2024-12-31', '2025-12-31', '2025', '31/12/2024–31/12/2025'); doi('2025-12-31', '2026-12-31', '2026', '31/12/2025–mới nhất'); doi('2026-09-15', '2026-12-31', 'tu_9_2026', '15/9/2026–mới nhất')
u = N.usd_rong.dropna(); ghi('5K_usd_moi_nhat', u.iloc[-1], 'điểm chỉ số, 1/2006=100', 'H.10', str(u.index[-1])[:10]); i = u.idxmax(); ghi('5K_usd_cao_nhat', u.max(), 'điểm chỉ số', 'H.10', str(i)[:10])
q = N[['my_2y', 'euro_2y']].dropna().iloc[-1]; ghi('5K_chenh_lech_moi_nhat', q.my_2y-q.euro_2y, 'điểm', 'Mỹ trừ euro, 2 năm', str(q.name)[:10])
json.dump({'phuong_phap_sha256': hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), 'so': SO}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in SO:
    k = s['khong_chac']; print(f"{s['id']:44s}{s['gia_tri']:9.3f} " + (f"[{k['thap']:.2f}; {k['cao']:.2f}]" if k else '') + f" n={s['n']} {s['ky']} {s.get('ghi_chu','')}")
