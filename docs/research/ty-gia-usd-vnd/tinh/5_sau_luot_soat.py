"""Phép tính thêm SAU lượt soát độc lập (mã S_). Chạy sau 2, 3; nối vào ket-qua.json."""
import contextlib, io, json, runpy
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parent.parent
with contextlib.redirect_stdout(io.StringIO()): G3 = runpy.run_path(str(B/'tinh/3_ghi_them.py'))
G = G3['G']; SO, them, q2, tongtre, ci, t, vnd, usd, dl, NK = (G[k] for k in ('SO', 'them', 'q2', 'tongtre', 'ci', 't', 'vnd', 'usd', 'dl', 'NK')); n0 = len(SO)
A = '2016-01'
q2('S_2A_toi_2021', t.vnd, 3, A, '2021-12', 'như 2A, dừng ở điểm đầu 12/2021')
q2('S_2C_toi_2021', t.vnd, 12, A, '2021-12', 'như 2C, dừng ở điểm đầu 12/2021', nw=12)
q2('S_2C_toi_2020', t.vnd, 12, A, '2020-12', 'như 2C, không dùng số nào sau 12/2021', nw=12)
b, s, r, D = tongtre(vnd, t.cl.diff(), 3, A, '2021-12', them_x=G['UL']); them('S_2B_toi_2021', b, G['D2'], 'như 2B, dừng ở 12/2021', f'{D.index[0]}–{D.index[-1]}', len(D), ci(b, s))
them('S_chau_a_2025_2026', np.median([tongtre(dl(t[c]), usd, 3, '2025-01', '2026-11')[0] for c in G['k7']]), '% USD so với đồng tiền đó / +1% USD thế giới', 'trung vị 7 đồng tiền châu Á', '2025-01–2026-11', 7)
f = pd.read_csv(B.parent/'fed/du-lieu/ngay.csv', index_col='ngay').usd_rong.dropna(); d12 = f.loc['2026-12-01':]
them('S_usd_12_2026', 100*(d12.mean()/t.usd_rong['2026-11']-1), '%', f'USD rộng, bình quân 1/12–{d12.index[-1]} so với bình quân tháng 11', '2026-12', len(d12))
them('S_vcb_2026', 100*(26150/26384-1), '%', 'giá bán USD của Vietcombank ngày 25/12/2026 (26.150) so với 28/12/2025 (26.384)', '2025-12-28–2026-12-25', 1)
them('S_tran_cuoi_2025', (25725-604)*1.05, 'đồng/USD', 'giá trần cuối 2025 = tỷ giá trung tâm 25.121 × 1,05', '2025-12', 1)
them('S_thang_nk_2025', 83.6/(NK/1.395), 'tháng nhập khẩu', 'dự trữ cuối 2025 chia nhập khẩu bình quân 11 tháng 2025 (mức 2026 chia 1,395)', '2025', 1)
d = json.load(open(B/'ket-qua.json')); d['so'] = SO; json.dump(d, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1, default=float)
for x in SO[n0:]: print(x['id'], x['gia_tri'], x['ky'], x['n'], x['khong_chac'])
