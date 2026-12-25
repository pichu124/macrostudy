"""Phép thêm sau (phuong-phap-ghi-them.md). Chạy sau 2_uoc_luong.py, nối vào ket-qua.json."""
import contextlib, io, json, runpy
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.api as sm
B = Path(__file__).resolve().parent.parent
g = runpy.run_path(str(B/'tinh/2_uoc_luong.py')); ghi, S, A, M, nw, D, DV, X, pc = (g[k] for k in ('ghi', 'S', 'A', 'M', 'nw', 'D', 'DV', 'X', 'pc')); n0 = len(S)
d = json.load(open(B/'tai/pcps.json'))['series']['docs'][0]; P = pd.Series(d['value'], pd.PeriodIndex(d['period'], freq='M')).astype(float)
j = pd.concat([M.vang, P], axis=1, keys=['a', 'b']).dropna(); e = 100*(j.a/j.b-1).abs(); j.to_csv(B/'du-lieu/doi_chieu_imf.csv')
ghi('P_doi_chieu_imf_max', e.max(), '%', 'lệch lớn nhất giữa World Bank và IMF, bình quân tháng', f'{j.index[0]}–{j.index[-1]}', len(j)); ghi('P_doi_chieu_imf_tb', e.mean(), '%', 'lệch trung bình', f'{j.index[0]}–{j.index[-1]}', len(j))
for t, a, b in (('8_2025_3_2026', '2025-08', '2026-03'), ('3_8_2026', '2026-03', '2026-08')): ghi('P_vang_'+t, 100*(M.vang[b]/M.vang[a]-1), '%', 'so với mức IMF nêu', f'{a}–{b}')
Z = A.loc['2022-01':]; r = sm.RLM(Z.y, sm.add_constant(Z[X])).fit(); c = r.conf_int()
for x in X:
    ghi(f'P_huber_2022_{x}', r.params[x], DV[x], 'Huber, sai số thường', '2022-01–2026-11', len(Z), c.loc[x]); q = nw(Z, [x]); ghi(f'P_mot_bien_2022_{x}', q.params[x], DV[x], 'một biến đứng một mình', '2022-01–2026-11', len(Z), q.conf_int().loc[x])
Y = A.loc['2022-01':'2023-12']; q = nw(Y, X)
for x in X: ghi(f'P_2022_2023_{x}', q.params[x], DV[x], 'như A', '2022-01–2023-12', len(Y), q.conf_int().loc[x])
s = (A.index >= '2022-01').astype(float); I = A.assign(s=s, rs=A.r*s, ds=A.d*s); C = ['r', 'd', 's', 'rs', 'ds']; ps = {k: nw(I.drop(k), C) for k in I.index}; pv = pd.Series({k: v.pvalues['rs'] for k, v in ps.items()})
ghi('P_gay_bo_tung_thang_p_max', pv.max(), 'p', f'p lớn nhất của phép thử gãy khi bỏ một tháng ({pv.idxmax()})', '2006-02–2026-11', len(pv)); ghi('P_gay_so_lan_p_tren_005', (pv > .05).sum(), 'lần', 'số tháng mà bỏ đi thì p vượt 0,05', '', len(pv))
A1 = A.drop([pd.Period('2008-10', 'M'), pd.Period('2008-11', 'M')]); q = nw(I.drop([pd.Period('2008-10', 'M'), pd.Period('2008-11', 'M')]), C); ghi('P_gay_bo_10_11_2008', q.params['rs'], DV['r'], 'phép thử gãy, bỏ 10 và 11/2008', '', len(A1), q.conf_int().loc['rs'], note=f"p={q.pvalues['rs']:.3f}")
q = nw(A1.loc[:'2021-12'], X); ghi('P_2006_2021_bo_2008_r', q.params['r'], DV['r'], '2006–2021 bỏ 10 và 11/2008', '', len(A1.loc[:'2021-12']), q.conf_int().loc['r'])
for t, zz in (('ca', A), ('2022', Z)): q = nw(zz, X); w = q.t_test('d = -1'); ghi(f'P_usd_khac_tru_1_{t}', q.params['d']+1, DV['d'], 'hệ số USD cộng 1: khác 0 là hơn phần đổi đơn vị', '', len(zz), w.conf_int()[0]+1, note=f'p={float(w.pvalue):.3f}')
for t, a, b in (('12_2021_10_2022', '2021-12', '2022-10'), ('10_2022_2_2026', '2022-10', '2026-02'), ('2013', '2012-12', '2013-12'), ('12_2018_7_2020', '2018-12', '2020-07'), ('8_2008', '2008-08', '2008-11'), ('7_2008', '2008-07', '2008-11'), ('2_3_2020', '2020-02', '2020-03'), ('10_11_2026', '2026-10', '2026-11')):
    k = f'{a}–{b}'; ghi(f'P_{t}_vang', 100*(M.vang[b]/M.vang[a]-1), '%', 'giá vàng', k); ghi(f'P_{t}_r', M.r10_thuc[b]-M.r10_thuc[a], 'điểm', 'lợi suất thực', k); ghi(f'P_{t}_d', 100*(M.usd_rong[b]/M.usd_rong[a]-1), '%', 'USD rộng', k); ghi(f'P_{t}_sp', 100*(M.sp500[b]/M.sp500[a]-1), '%', 'S&P 500', k)
z = 100*M[['vang', 'sp500']].pct_change().dropna(); w = z[z.sp500 <= -5]; print(w.round(1).to_string())
for t, v in (('truoc_2022', w.loc[:'2021-12']), ('tu_2022', w.loc['2022-01':])): ghi(f'P_cp_giam_{t}', len(v), 'tháng', 'S&P giảm từ 5%', t); ghi(f'P_cp_giam_vang_len_{t}', (v.vang > 0).sum(), 'tháng', 'trong đó vàng lên', t, len(v))
ghi('P_nam_2026_chua_ro', g['pc'](100*np.log(M.vang['2026-11']/M.vang['2026-02']) - 100*np.log(1+[x for x in S if x['id'] == 'n26_xuong_doan_A2022'][0]['gia_tri']/100)), '%', 'phần giảm 2–11/2026 còn lại sau khi trừ r và USD (hệ số 2022–2026)', '2026-02–2026-11')
ghi('r_moi_nhat', 2.87, '%', 'lợi suất thực 10 năm, Bộ Tài chính Mỹ', '2026-12-24'); ghi('usd_moi_nhat', 125.8799, 'chỉ số', 'USD rộng, H.10', '2026-12-18'); ghi('r_12_2021', M.r10_thuc['2021-12'], '%', 'bình quân tháng', '2021-12')
A0 = A.loc[:'2021-12']
for x in X: q = nw(A0, [x]); ghi(f'P_mot_bien_2006_2021_{x}', q.params[x], DV[x], 'một biến đứng một mình', '2006-02–2021-12', len(A0), q.conf_int().loc[x])
for t, zz in (('2006_2021', A0), ('2022_2026', Z)): ghi(f'P_r_d_di_cung_{t}', zz.r.corr(zz.d), 'tương quan', 'Δr với Δ%USD', t, len(zz))
N = pd.read_csv(B/'du-lieu/ngay_2026.csv', index_col='ngay')
for t, a, b in (('thang_3', '2026-02-27', '2026-03-26'), ('9_20_11', '2026-11-09', '2026-11-20')):
    ghi(f'N_{t}_r', N.my_10y_thuc[b]-N.my_10y_thuc[a], 'điểm', 'lợi suất thực 10 năm, theo ngày', f'{a}–{b}'); ghi(f'N_{t}_d', 100*(N.usd_rong[b]/N.usd_rong[a]-1), '%', 'USD rộng, theo ngày', f'{a}–{b}')
F = pd.read_csv(B/'du-lieu/CHI_TREN_MAY_TAM_finhay_xau.csv', index_col='ngay')
for k, day, c in (('F_dinh_dong', '2026-01-28', 'dong'), ('F_dinh_trong_ngay', '2026-01-29', 'cao'), ('F_truoc_chien_su', '2026-02-27', 'dong'), ('F_26_3', '2026-03-26', 'dong'), ('F_20_11', '2026-11-20', 'dong'), ('F_24_12', '2026-12-24', 'dong')): ghi(k, F.loc[day, c], 'USD/ounce', 'Finhay XAU', day, kn=True)
f = lambda a, b: 100*(F.dong[b]/F.dong[a]-1)
ghi('F_30_1', f('2026-01-29', '2026-01-30'), '%', 'một ngày', '30/1/2026', kn=True); ghi('F_thang_3', f('2026-02-27', '2026-03-26'), '%', 'từ trước chiến sự', '27/2–26/3/2026', kn=True); ghi('F_9_20_11', f('2026-11-09', '2026-11-20'), '%', '', '9–20/11/2026', kn=True); ghi('F_tu_dinh', f('2026-01-28', '2026-12-24'), '%', 'từ đỉnh giá đóng cửa', '28/1–24/12/2026', kn=True)
k = json.load(open(B/'ket-qua.json')); k['so'] = S; json.dump(k, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for x in S[n0:]: print(x['id'], x['gia_tri'], (x['khong_chac']['thap'], x['khong_chac']['cao']) if x['khong_chac'] else '', x['n'] or '', x.get('ghi_chu', ''), x['cach'] if 'max' in x['id'] else '')
