"""Ước lượng theo phuong-phap.md; ghi ket-qua.json (phần thêm sau ở 3_ghi_them.py)."""
import hashlib, json, warnings
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
warnings.filterwarnings('ignore')
B = Path(__file__).resolve().parent.parent; O = B/'du-lieu'; S = []
def ghi(i, v, dv, cach, ky, n=None, kc=None, kieu='95%', note=None, kn=False):
    x = dict(id=i, gia_tri=round(float(v), 3), don_vi=dv, cach=cach, ky=ky, n=n, khong_chac=dict(thap=round(float(kc[0]), 3), cao=round(float(kc[1]), 3), kieu=kieu) if kc is not None else None, dung_ket_noi=kn)
    if note: x['ghi_chu'] = note
    S.append(x)
M = pd.read_csv(O/'thang.csv', index_col='thang')[['vang', 'r10_thuc', 'usd_rong', 'sp500']]; M.index = pd.PeriodIndex(M.index, freq='M')
D = pd.DataFrame({'y': 100*np.log(M.vang).diff(), 'r': M.r10_thuc.diff(), 'd': 100*np.log(M.usd_rong).diff()})
DV = {'r': '% giá vàng / +1 điểm lợi suất thực 10 năm', 'd': '% giá vàng / +1% USD rộng'}
def nw(d, cot, tre=3):
    return sm.OLS(d.y, sm.add_constant(d[cot])).fit(cov_type='HAC', cov_kwds=dict(maxlags=tre, use_correction=True))
def bao(ten, m, cot, cach, d):
    ky = f'{d.index[0]}–{d.index[-1]}'; ci = m.conf_int()
    for c in cot: ghi(f'{ten}_{c}', m.params[c], DV.get(c, ''), cach, ky, len(d), ci.loc[c])
    return m
X = ['r', 'd']; A = D.dropna()
m = bao('A', nw(A, X), X, 'tháng, hai biến cùng lúc, OLS, Newey–West 3', A)
for c in X:
    lo, hi = m.conf_int().loc[c]; ky = f'{A.index[0]}–{A.index[-1]}'
    ghi(f'A_{c}_95_thap', lo, DV[c], 'đầu dưới khoảng 95% của A', ky, len(A)); ghi(f'A_{c}_95_cao', hi, DV[c], 'đầu trên khoảng 95% của A', ky, len(A))
ghi('A_R2', 100*m.rsquared, '% biến động', 'A', ky, len(A)); ghi('A_moc', m.params['const'], '%/tháng', 'hệ số tự do của A', ky, len(A), m.conf_int().loc['const'])
ghi('A_sd_du', m.resid.std(), '%', 'độ lệch chuẩn phần dư của A', ky, len(A))
hub = lambda d: sm.RLM(d.y, sm.add_constant(d[X])).fit().params
h = hub(A); rng = np.random.default_rng(15); n = len(A); bs = []
for _ in range(2000):
    st = rng.integers(0, n-5, n//6+1); ix = np.concatenate([np.arange(s, s+6) for s in st])[:n]; bs.append(hub(A.iloc[ix]).values)
lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
for k, c in enumerate(X, 1): ghi(f'A2_{c}', h[c], DV[c], 'Huber, bootstrap khối 6 tháng', ky, n, (lo[k], hi[k]))
L = pd.DataFrame({'y': np.log(M.vang)*100, 'r': M.r10_thuc, 'd': np.log(M.usd_rong)*100}).loc['2006-01':]
Q3 = L.iloc[::-1].iloc[::3].iloc[::-1].diff().dropna(); bao('A3', nw(Q3, X, 1), X, 'thay đổi 3 tháng không chồng nhau, NW 1', Q3)
for c in X: z = D[['y', c]].dropna(); bao('A4', nw(z, [c]), [c], 'một biến đứng một mình', z)
for t, a, b in (('2006_2021', '2006-02', '2021-12'), ('2022_2026', '2022-01', '2026-11'), ('2024_2026', '2024-01', '2026-11')):
    z = A.loc[a:b]; q = bao(f'A_{t}', nw(z, X), X, f'như A, {t}', z); ghi(f'A_{t}_moc', q.params['const'], '%/tháng', 'hệ số tự do: vàng tự lên khi r và USD đứng yên', f'{a}–{b}', len(z), q.conf_int().loc['const']); ghi(f'A_{t}_R2', 100*q.rsquared, '%', 'R2', f'{a}–{b}', len(z))
I = A.copy(); s = (I.index >= '2022-01').astype(float); I['s'] = s; I['rs'] = I.r*s; I['ds'] = I.d*s
q = nw(I, ['r', 'd', 's', 'rs', 'ds'])
for c, t in (('rs', 'r'), ('ds', 'd'), ('s', 'moc')): ghi(f'gay_2022_{t}', q.params[c], DV.get(t, '%/tháng'), 'hệ số tương tác từ 1/2022 (đổi bao nhiêu so với trước)', ky, n, q.conf_int().loc[c], note=f'p={q.pvalues[c]:.3f}')
# ngoài mẫu
tr = nw(A.loc[:'2021-12'], X); f = A.loc['2022-01':]; p = tr.params['const'] + f[X] @ tr.params[X]; p0 = f[X] @ tr.params[X]
kk = '12/2021–11/2026'; pc = lambda v: 100*(np.exp(v/100)-1)
ghi('ngoai_mau_that', pc(f.y.sum()), '%', 'giá vàng thật cộng dồn', kk, len(f)); ghi('ngoai_mau_doan', pc(p.sum()), '%', 'đoán từ A tới 12/2021, có hệ số tự do', kk, len(f)); ghi('ngoai_mau_doan_khong_moc', pc(p0.sum()), '%', 'như trên, chỉ phần do r và USD', kk, len(f))
ghi('ngoai_mau_r', M.r10_thuc['2026-11']-M.r10_thuc['2021-12'], 'điểm', 'thay đổi lợi suất thực', kk); ghi('ngoai_mau_d', pc(A.d.loc['2022-01':].sum()), '%', 'thay đổi USD rộng', kk)
ghi('ngoai_mau_mse', (1-((f.y-p)**2).sum()/((f.y-tr.model.endog.mean())**2).sum())*100, '%', 'sai số bình phương từng tháng giảm bao nhiêu so với đoán bằng trung bình cũ', kk, len(f))
for t, a, b in (('2006_2021', '2006-01', '2021-12'), ('2022_2026', '2022-01', '2026-11')):
    z = L.loc[a:b]; ghi(f'tuong_quan_muc_{t}', z.y.corr(z.r), 'tương quan', 'mức giá vàng (log) với mức lợi suất thực', f'{a}–{b}', len(z), note='hai chuỗi có xu hướng, chỉ để kể')
# phải ra số không
z = A.copy(); z['r_sau'] = z.r.shift(-1); z['d_sau'] = z.d.shift(-1); z = z.dropna(); q = nw(z, ['r', 'd', 'r_sau', 'd_sau'])
for c in ('r', 'd'): ghi(f'gia_thang_sau_{c}', q.params[c+'_sau'], DV[c], 'hệ số của tháng SAU, phải bằng 0', ky, len(z), q.conf_int().loc[c+'_sau'], note=f"p={q.pvalues[c+'_sau']:.3f}")
g = []
for k in range(12, n-12): Z = A.copy(); Z[X] = np.roll(A[X].values, k, axis=0); g.append(sm.OLS(Z.y, sm.add_constant(Z[X])).fit().params[X].values)
lo, hi = np.percentile(g, [2.5, 97.5], axis=0)
for k, c in enumerate(X): ghi(f'gia_dich_vong_{c}', np.median(np.array(g)[:, k]), DV[c], 'dịch vòng, trung vị và 95% giữa', ky, len(g), (lo[k], hi[k]), '95% giữa của các lần dịch')
# quan hệ 3
K = pd.read_csv(O/'kho_vang_quy.csv', index_col='quy'); K.index = pd.PeriodIndex(K.index.str.replace('-', ''), freq='Q'); T = 31.1034768
mua = (K.phat_trien+K.dang_phat_trien).diff()*T; W = pd.DataFrame({'m': mua/100})
MQ = M.groupby(M.index.asfreq('Q')).mean(); W['y'] = 100*np.log(MQ.vang).diff(); W['r'] = MQ.r10_thuc.diff(); W['d'] = 100*np.log(MQ.usd_rong).diff()
W['m_truoc'] = W.m.shift(1); W['m_sau'] = W.m.shift(-1); W['y_truoc'] = W.y.shift(1); DV['m'] = DV['m_truoc'] = DV['m_sau'] = '% giá vàng mỗi quý / +100 tấn mua ròng đã báo cáo'
V = W.loc['2010Q1':'2025Q2']; bo = V.index != pd.Period('2015Q2'); V0 = V[bo]
def b3(t, d, cot, ten, cach): d = d.dropna(subset=['y']+cot); q = nw(d, cot, 2); ghi(t, q.params[ten], DV[ten], cach, f'{d.index[0]}–{d.index[-1]}', len(d), q.conf_int().loc[ten], note=f'p={q.pvalues[ten]:.3f}')
b3('C_mua', V0, ['m', 'r', 'd'], 'm', 'quý, kèm r và USD, NW 2'); b3('C_mua_ca_2015', V, ['m', 'r', 'd'], 'm', 'như C, không bỏ quý 2/2015')
b3('C2_mua', V0, ['m'], 'm', 'quý, chỉ lượng mua'); b3('C3_mua_quy_truoc', V[(V.m_truoc < 5)], ['m_truoc', 'r', 'd'], 'm_truoc', 'lượng mua quý trước'); b3('C_gia_quy_sau', V[(V.m_sau < 5) & bo], ['m', 'm_sau', 'r', 'd'], 'm_sau', 'lượng mua quý SAU, phải bằng 0')
z = V0.dropna(subset=['y_truoc']); q = sm.OLS(z.m*100, sm.add_constant(z[['y_truoc']])).fit(cov_type='HAC', cov_kwds=dict(maxlags=2)); ghi('C_nguoc', q.params['y_truoc'], 'tấn mua mỗi quý / vàng lên 1% quý trước', 'chiều ngược', '2010Q1–2025Q2', len(z), q.conf_int().loc['y_truoc'])
for a in range(2010, 2025): ghi(f'mua_{a}', mua.loc[f'{a}Q1':f'{a}Q4'].sum(), 'tấn', 'thay đổi kho vàng đã báo cáo, IMF', str(a))
# hoảng loạn
v = pd.read_csv(O/'vix_ngay.csv', index_col='ngay', parse_dates=True).vix; cao = v[v >= 40].index; dot = [x for i, x in enumerate(cao) if i == 0 or (x-cao[i-1]).days >= 180]
R = []
for x in dot:
    t = pd.Period(x, 'M'); tr0 = M.vang[t-1]; R.append((x.date(), v[x], 100*(M.vang[t]/tr0-1), 100*(M.vang[t+3]/tr0-1), 100*(M.sp500[t]/M.sp500[t-1]-1)))
R = pd.DataFrame(R, columns=['ngay', 'vix', 'vang_thang_do', 'vang_sau_3_thang', 'sp500_thang_do']); R.to_csv(O/'ra_dot_hoang_loan.csv', index=False)
kq = f'{len(R)} đợt, VIX từ 40'
ghi('hoang_so_dot', len(R), 'đợt', 'VIX đóng cửa từ 40, cách nhau 180 ngày', '1990–2026'); ghi('hoang_len_thang_do', (R.vang_thang_do > 0).sum(), 'đợt', 'vàng lên trong tháng đó', kq, len(R)); ghi('hoang_len_3_thang', (R.vang_sau_3_thang > 0).sum(), 'đợt', 'vàng cao hơn sau ba tháng', kq, len(R))
for _, x in R.iterrows(): ghi(f'hoang_{x.ngay:%Y_%m}', x.vang_thang_do, '%', 'vàng tháng đó so với tháng trước', str(x.ngay), note=f'sau 3 tháng {x.vang_sau_3_thang:.1f}%; S&P {x.sp500_thang_do:.1f}%'); ghi(f'hoang_{x.ngay:%Y_%m}_3t', x.vang_sau_3_thang, '%', 'vàng ba tháng sau so với tháng trước đợt', str(x.ngay))
z = 100*M[['vang', 'sp500']].pct_change().dropna(); w = z[z.sp500 <= -5]; w.to_csv(O/'ra_thang_co_phieu_giam.csv'); ghi('cp_giam_so_thang', len(w), 'tháng', 'S&P bình quân tháng giảm từ 5%', '2/1990–11/2026'); ghi('cp_giam_vang_len', (w.vang > 0).sum(), 'tháng', 'trong đó vàng lên', '2/1990–11/2026', len(w)); ghi('moi_thang_vang_len', 100*(z.vang > 0).mean(), '% số tháng', 'mọi tháng', '2/1990–11/2026', len(z)); ghi('cp_giam_vang_tb', w.vang.mean(), '%', 'vàng đổi trung bình trong các tháng đó', '2/1990–11/2026', len(w))
# 2026
q26 = nw(A.loc['2022-01':], X)
for t, a, b in (('len', '2025-12', '2026-02'), ('xuong', '2026-02', '2026-11'), ('9_11', '2026-09', '2026-11')):
    dr = M.r10_thuc[b]-M.r10_thuc[a]; dd = 100*np.log(M.usd_rong[b]/M.usd_rong[a]); k = f'{a}–{b}'
    ghi(f'n26_{t}_that', 100*(M.vang[b]/M.vang[a]-1), '%', 'giá vàng thật', k); ghi(f'n26_{t}_r', dr, 'điểm', 'lợi suất thực đổi', k); ghi(f'n26_{t}_d', pc(dd), '%', 'USD rộng đổi', k)
    for w2, mm in (('A', m), ('A2022', q26)): ghi(f'n26_{t}_doan_{w2}', pc(mm.params.r*dr+mm.params.d*dd), '%', f'phần do r và USD, hệ số của {w2}', k); ghi(f'n26_{t}_doan_{w2}_r', pc(mm.params.r*dr), '%', f'phần do r, {w2}', k); ghi(f'n26_{t}_doan_{w2}_d', pc(mm.params.d*dd), '%', f'phần do USD, {w2}', k)
for t in ('2025-12', '2026-01', '2026-02', '2026-07', '2026-08', '2026-09', '2026-11'): ghi('gia_'+t.replace('-', '_'), M.vang[t], 'USD/ounce', 'bình quân tháng', t); ghi('r_'+t.replace('-', '_'), M.r10_thuc[t], '%', 'lợi suất thực 10 năm bình quân tháng', t)
json.dump({'phuong_phap_sha256': hashlib.sha256((B/'phuong-phap.md').read_bytes()).hexdigest(), 'so': S}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    for x in S: print(x['id'], x['gia_tri'], (x['khong_chac']['thap'], x['khong_chac']['cao']) if x['khong_chac'] else '', x['n'] or '', x.get('ghi_chu', ''))
    print(R.round(1).to_string()); print(w.shape)
