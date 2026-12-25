"""Hàm dùng chung: đọc dữ liệu, thuế theo ngày, hồi quy, ghi kết quả."""
import os, json, re, datetime as D
import numpy as np, pandas as pd, statsmodels.api as sm
GOC = './'
DL = GOC + 'du-lieu/'
LIT = 158.987          # lít trong một thùng (42 gallon Mỹ)
RNG = 20261225         # hạt ngẫu nhiên cố định
KQ, LOG = [], []

def ghi(id, gia_tri, don_vi, cach, ky, n, thap=None, cao=None, kieu='', the=None, qh=None, ghi_chu='', **them):
    def s(x):
        if x is None: return None
        if isinstance(x, (float, np.floating)): return None if not np.isfinite(x) else round(float(x), 5)
        if isinstance(x, (np.integer,)): return int(x)
        return x
    if any(k['id'] == id for k in KQ): raise ValueError('trùng id ' + id)
    r = dict(id=id, the=the, quan_he=qh, gia_tri=s(gia_tri), don_vi=don_vi, cach=cach, ky=ky, n=s(n),
             khong_chac=dict(thap=s(thap), cao=s(cao), kieu=kieu), ghi_chu=ghi_chu)
    r.update({k: s(v) for k, v in them.items()}); KQ.append(r); return r

def gia(id): return next(k for k in KQ if k['id'] == id)
def doc(t, **k): return pd.read_csv(DL + t + '.csv', dtype=k.pop('dtype', None), **k)
def d(x): return pd.Timestamp(x)

# ---------- thuế ----------
_t = doc('thue_xang_dau'); _t['tu_ngay'] = pd.to_datetime(_t.tu_ngay); _t['den_ngay'] = pd.to_datetime(_t.den_ngay).fillna(d('2100-01-01'))
CON = dict(e5=.05, ron95=0., e10=.10, diesel=0.)
COT = dict(e5='xang_e5', ron95='xang_khoang', e10='xang_e10', diesel='dau_diesel')
def thue(ngay, sp):
    """Trả (v, m hữu hiệu, s, n_mfn) áp dụng cho kỳ giá công bố ngày này. Kỳ 26/3/2026 áp từ 24h nên lấy mức của 27/3."""
    ngay = d(ngay)
    if ngay == d('2026-03-26'): ngay = d('2026-03-27')
    r = {}
    for s in ('bvmt', 'ttdb', 'nhap_khau_mfn', 'vat'):
        x = _t[(_t.sac_thue == s) & (_t.tu_ngay <= ngay) & (_t.den_ngay >= ngay)]
        if len(x) != 1:
            r[s] = np.nan; continue
        x = x.iloc[0]
        r[s] = (x['dau_diesel'] if sp == 'diesel' else x['xang_khoang'] * (1 - CON[sp])) if s == 'bvmt' else x[COT[sp]] / 100
    return r['vat'], r['bvmt'], r['ttdb'], r['nhap_khau_mfn']
def truoc_thue(P, v, m, s): return (P / (1 + v) - m) / (1 + s)
def sau_thue(N, v, m, s): return (N * (1 + s) + m) * (1 + v)

# ---------- hồi quy ----------
def hac(y, X, L=6):
    X = pd.DataFrame(X).astype(float); y = pd.Series(np.asarray(y, float), index=X.index)
    ok = X.notna().all(axis=1) & y.notna()
    return sm.OLS(y[ok], X[ok]).fit(cov_type='HAC', cov_kwds=dict(maxlags=L, use_correction=True))
def tong(m, cot):
    """Tổng hệ số các cột, kèm sai số chuẩn, khoảng 95%, p."""
    w = np.array([1. if c in cot else 0. for c in m.model.exog_names]); t = m.t_test(w)
    e, s = float(np.squeeze(t.effect)), float(np.squeeze(t.sd))
    return e, s, e - 1.96 * s, e + 1.96 * s, float(np.squeeze(t.pvalue))
def khoi(y, X, cot, dai=8, lan=2000, hat=RNG):
    """Lấy mẫu lại theo khối các dòng (y, X); khoảng 95% của tổng hệ số."""
    X = pd.DataFrame(X).astype(float); y = pd.Series(np.asarray(y, float), index=X.index)
    ok = X.notna().all(axis=1) & y.notna(); A = X[ok].values; b = y[ok].values; n = len(b)
    w = np.array([1. if c in cot else 0. for c in X.columns]); g = np.random.default_rng(hat); r = []
    for _ in range(lan):
        i = (g.integers(0, n, int(np.ceil(n / dai)))[:, None] + np.arange(dai)).ravel()[:n] % n
        r.append(w @ np.linalg.lstsq(A[i], b[i], rcond=None)[0])
    return np.percentile(r, 2.5), np.percentile(r, 97.5)
def tre(s, ds): return pd.DataFrame({f'b{k}': s.shift(k) for k in ds}, index=s.index)
