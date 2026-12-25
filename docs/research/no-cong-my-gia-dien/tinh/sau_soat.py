"""Thêm sau khi soát (25/12/2026), chạy sau tinh.py. Chỉ dùng để hạ bậc, không nâng bậc."""
import csv, json
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parent.parent
k = json.loads((B/'ket-qua.json').read_text()); S = [x for x in k['so'] if not x['id'].startswith(('34S_', '35S_'))]; g = {x['id']: x['gia_tri'] for x in S}
def t(id, v, dv, cach, ky, n=1, kc=None):
    S.append(dict(id=id, gia_tri=round(float(v), 3), don_vi=dv, cach=cach+'; thêm sau khi soát', ky=ky, n=int(n), khong_chac=kc, dung_ket_noi=False)); print(id, round(float(v), 3), n, kc)
L = [r for r in csv.DictReader(open(B/'du-lieu/lai_my_ngay.csv')) if r['my_2y'] and r['my_10y']]; d = [r['ngay'] for r in L]; a, b = (np.array([float(r[c]) for r in L]) for c in ('my_2y', 'my_10y'))
H = {r['ngay'] for r in csv.DictReader(open(B/'du-lieu/ngay_hop_fed.csv'))}; I = {i for i, x in enumerate(d) if x in H}
for id, tu in (('34S_ngay_thuong', '2000'), ('34S_ngay_thuong_2022', '2022')):
    J = np.array([i for i in range(1, len(d)) if d[i] >= tu and not {i-1, i, i+1} & I]); x, y = a[J]-a[J-1], b[J]-b[J-1]; X = np.c_[x, np.ones(len(x))]; V = np.linalg.inv(X.T@X); q = V@X.T@y; e = y-X@q; se = (V@(X.T*e**2)@X@V)[0, 0]**.5
    t(id, q[0], 'điểm % lãi 10 năm / +1 điểm % lãi 2 năm', 'ngày Fed không họp, bỏ cả ngày sát trước và sau', d[J[0]]+' tới '+d[J[-1]], len(J), dict(thap=round(float(q[0]-1.96*se), 3), cao=round(float(q[0]+1.96*se), 3), kieu='95%, sai số chịu được phương sai thay đổi'))
t('34S_georgia_10', g['34E_georgia_10n_thuc']/100*10, 'điểm % lãi / nợ dự kiến thêm 10 điểm % GDP', 'lãi 10 năm đã trừ lạm phát, bảng 1 của bài Georgia, nhân 10', '1/2021')
for h in (200, 350): t(f'35S_ho_{h}_sau_thue', (g[f'35D_ho_{h}_moi']*1.10/(g[f'35D_ho_{h}_cu']*1.08)-1)*100, '%', f'hộ dùng {h} kWh: tiền từ 1/1/2027 (thuế 10%) so với trước 1/11/2026 (thuế 8%)', '1/2027')
k['so'] = S; (B/'ket-qua.json').write_text(json.dumps(k, ensure_ascii=False, indent=1))
