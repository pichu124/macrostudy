"""Phép tính nghĩ ra SAU khi thấy kết quả của 2_tinh.py. Nối vào ket-qua.json."""
import json, runpy
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parent.parent
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(str(B/'tinh/2_tinh.py'))
SO, them, tongtre, ci, vnd, usd, t, DV = (G[k] for k in ('SO', 'them', 'tongtre', 'ci', 'vnd', 'usd', 't', 'DV')); n0 = len(SO)
from scipy import stats
v2 = vnd.copy(); v2.loc['2022-10':'2023-01'] = np.nan
for id, a in (('T_1A_bo_4_thang', '2016-01'), ('T_1A_2022_2026_bo_4_thang', '2022-01')):
    b, s, r, D = tongtre(v2, usd, 3, a, '2026-11'); them(id, b, DV, 'như 1A, bỏ 10/2022–1/2023', f'{a}–2026-11', len(D), ci(b, s))
b, s, r, D = tongtre(vnd, usd, 3, '2025-01', '2026-11'); them('T_1A_2025_2026', b, DV, 'như 1A, chỉ 2025–2026', '2025-01–2026-11', len(D), ci(b, s))
dt = G['dt']; F = pd.concat({f'F{k}': usd.shift(-k) for k in (1, 2, 3)}, axis=1)
b, s, r, D = tongtre(dt, usd, 3, '2016-01', '2025-05', them_x=F); c = np.array([1. if q.startswith('F') else 0. for q in r.params.index]); bb = c@r.params.values; ss = np.sqrt(c@np.asarray(r.cov_params())@c)
them('T_du_tru_usd_thang_sau', bb, '% dự trữ / +1% USD', 'USD 1–3 tháng SAU với dự trữ; phải gần 0', '2016-01–2025-05', len(D), ci(bb, ss), f'p = {2*stats.norm.sf(abs(bb/ss)):.3f}')
cung = [(vnd.loc[f'{y}-01':f'{y}-12'], y) for y in range(2016, 2027)]
k = [1 if np.sign(G['pc'](1)) else 0] if False else None
nam = {x['id']: x['gia_tri'] for x in SO}; dau = [(y, nam[f'nam_{y}_vnd']*nam[f'nam_{y}_usd'] > 0) for y in range(2016, 2027)]
them('T_so_nam_cung_chieu', sum(d for _, d in dau), 'năm trong 11 năm', 'USD/VND và USD thế giới cùng chiều, tháng cuối năm so tháng 12 trước', '2016–2026', 11, None, 'ngược chiều: ' + ', '.join(str(y) for y, d in dau if not d))
S = pd.concat([vnd, usd], axis=1).loc['2016-01':'2026-11'].dropna(); S.columns = ['v', 'u']; m = S[S.u.abs() >= 1]
them('T_thang_cung_chieu', 100*(np.sign(m.v) == np.sign(m.u)).mean(), '% số tháng', 'tháng USD thế giới đổi từ 1% trở lên, USD/VND cùng chiều', '2016-01–2026-11', len(m))
them('T_trung_tam_2026', 100*(25701/(25725-604)-1), '%', 'tỷ giá trung tâm 25/12/2026 so với cuối 2025 (25.725 − 604 = 25.121)', '2025-12–2026-12', 1)
them('T_tran_25_12', 25701*1.05, 'đồng/USD', 'giá trần = tỷ giá trung tâm 25.701 × 1,05', '2026-12-25', 1); them('T_ban_duoi_tran_25_12', 25701*1.05-26150, 'đồng/USD', 'giá bán Vietcombank 26.150 thấp hơn giá trần', '2026-12-25', 1)
them('T_vi_du_2000', 2000*26150*.02, 'đồng', 'ví dụ: khoản 2.000 USD, tỷ giá tăng 2% từ 26.150', '2026-12-25', 1)
q = 82.653/G['NK']; [x.update(gia_tri=round(q, 4), ghi_chu='dự trữ 8/2026 là 82,653 tỷ USD, qua Finhay') for x in SO if x['id'] == 'thang_nk_827']
them('du_tru_2026_08', 82.653, 'tỷ USD', 'dự trữ ngoại hối cuối 8/2026, qua Finhay', '2026-08', 1, kn=True)
for x in SO:
    if x['id'].startswith('1G_du_tru'): x['don_vi'] = '% dự trữ ngoại hối / +1% USD thế giới'
    elif x['id'].startswith('1G_suc_ep'): x['don_vi'] = '% (USD/VND cộng phần dự trữ giảm) / +1% USD thế giới'
    elif x['id'].startswith('nuoc_'): x['don_vi'] = '% USD so với đồng tiền đó / +1% USD thế giới'
d = json.load(open(B/'ket-qua.json')); d['so'] = SO; json.dump(d, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1, default=float)
for x in SO[n0:]: print(x['id'], x['gia_tri'], x['n'], x['khong_chac'], x.get('ghi_chu', ''))
