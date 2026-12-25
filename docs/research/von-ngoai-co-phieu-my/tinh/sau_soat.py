"""Các số thêm sau khi có người soát (25/12/2026), ngoài kế hoạch ghi trước. Chạy sau tinh.py."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
G = Path(__file__).resolve().parents[1]; D = G/'du-lieu'; S = []

def nw(y, X, L):
    n = len(y); X = np.c_[np.ones(n), X]; iv = np.linalg.inv(X.T@X); b = iv@X.T@y; u = (X.T*(y-X@b)).T
    S = u.T@u
    for l in range(1, L+1):
        g = u[l:].T@u[:-l]; S = S + (1-l/(L+1))*(g+g.T)
    se = np.sqrt(np.diag(iv@S@iv)*n/(n-X.shape[1])); return b, b-1.96*se, b+1.96*se

def ghi(i, v, dv, cach, ky, n=None, kc=None, kn=False):
    S.append(dict(id=i, gia_tri=round(float(v), 3), don_vi=dv, cach=cach, ky=ky, n=n, dung_ket_noi=kn, ghi_chu='Thêm sau khi soát',
                  khong_chac=None if kc is None else {'thap': round(float(kc[0]), 3), 'cao': round(float(kc[1]), 3), 'kieu': '95%'}))

b = pd.read_csv(D/'bop_quy.csv', keep_default_na=False); g = pd.read_csv(D/'gdp_nam.csv', keep_default_na=False)
gd = {int(r.nam): float(r.usd) for r in g[g.nuoc == 'VN'].itertuples() if r.usd}
v = b[(b.nuoc == 'VN') & (b.chuoi == 'BFPL_BP6_USD')]
y = pd.Series({r.quy.replace('-', ''): float(r.trieu_usd)*4e6/gd[int(r.quy[:4])]*100 for r in v.itertuples()}).sort_index()
f = pd.read_csv(D/'quy_my.csv').set_index('quy').ls_fed; u = pd.read_csv(D/'usd_quy.csv').set_index('quy').usd_rong
d = pd.DataFrame({'y': y, 'F': f.diff(4), 'U': (100*np.log(u)).diff(4), 'yl': y.shift(1)})
dv = 'điểm % GDP / +1% USD'
x = d[['y', 'F', 'U']].dropna()['2015Q1':]; m, a, c = nw(x.y.values, x[['F', 'U']].values, 4)
ghi('20S_tu_2015_usd', m[2], dv, 'như 20A, từ 2015', '2015–2024', len(x), (a[2], c[2]))
x = d.dropna(); m, a, c = nw(x.y.values, x[['F', 'U', 'yl']].values, 4)
ghi('20S_them_tre_usd', m[2], dv, 'như 20A, thêm vốn quý trước', '2007–2024', len(x), (a[2], c[2]))
s = pd.read_csv(D/'sp500_thang.csv'); s.index = s.Date.str[:7]
t = D/'CHI_TREN_MAY_TAM_khoi_ngoai_ngay.csv'
if t.exists():
    k = pd.read_csv(t).set_index('ngay'); r = (k.mua-k.ban)/1e12
    ghi('20S_hai_phien', r['2026-10-09']+r['2026-11-25'], 'nghìn tỉ đồng mua ròng', 'Finhay, cộng hai phiên 9/10 và 25/11/2026', '2026', 2, None, True)
P = 100*np.log(s.SP500); E = 100*np.log(s.Earnings); R = s['Long Interest Rate']
x = pd.DataFrame({'p': P.diff(12), 'R': R.diff(12), 'e': E.diff(12)}).loc['2023-01':'2026-09'].dropna()
m, a, c = nw(x.p.values, x[['R', 'e']].values, 12)
ghi('21S_tu_2023_ls', m[1], '% giá / +1 điểm lãi suất 10 năm', 'như 21A, từ 2023', '2023–9/2026', len(x), (a[1], c[1]))
k = json.load(open(G/'ket-qua.json')); m = {x['id'] for x in S}
k['so'] = [x for x in k['so'] if x['id'] not in m] + S
json.dump(k, open(G/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for x in S: print(x['id'], x['gia_tri'], x['khong_chac'])
