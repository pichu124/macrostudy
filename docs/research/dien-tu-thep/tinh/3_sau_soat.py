"""Thêm sau khi soát (25/12/2026), chạy sau 2_tinh.py. Chỉ dùng để hạ bậc, không nâng bậc."""
import contextlib, io, json
from pathlib import Path
B = Path(__file__).resolve().parents[1]
m = dict(__file__=str(B/'tinh/2_tinh.py')); goc = (B/'tinh/2_tinh.py').read_text().split('\njson.dump(')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(goc, m)
pd, F, hq, yoy, V, e, kd, bea, lag, px, oq, so, ghi = (m[i] for i in 'pd F hq yoy V e kd bea lag px oq so ghi'.split()); n0 = len(so); T = '; thêm sau khi soát'
z = pd.read_csv(B/'du-lieu/xuat_quy_2019.csv').set_index(['hang', 'ky']).trieu_usd; t = V['xuat', 'tong'].copy()
for k in ('2019Q3', '2019Q4'):
    if ('tong', k) in z.index: t[pd.Period(k)] = z['tong', k]/1e3
khac = yoy(t.sort_index()-V['xuat', 'dien_tu']-V['xuat', 'dien_thoai']); chung = khac.index.intersection(e.index)
D1, D2 = '% xuất khẩu hàng khác / +1%', 'chênh giữa điện tử và hàng khác / +1%'
hq('S_khac_han_dai', khac, F(kd=kd), D1, 'mọi hàng trừ điện tử, điện thoại, theo Hàn + Đài'+T); hq('S_chenh_han_dai', (e-khac)[chung], F(kd=kd), D2, 'theo Hàn + Đài'+T)
hq('S_khac_my_may_tinh', khac, F(b=bea), D1, 'mọi hàng trừ điện tử, điện thoại, theo tiền Mỹ mua máy tính'+T); hq('S_chenh_my_may_tinh', (e-khac)[chung], F(b=bea), D2, 'theo tiền Mỹ mua máy tính'+T)
hq('S_P1_bo_2021', px[[i.year != 2021 for i in px.index]], F(o=oq, o1=lag(oq, 1)), '% giá thép xuất / +1% quặng', 'như P1, bỏ năm 2021'+T, ['o', 'o1'])
n = pd.read_csv(B/'du-lieu/nhap_theo_nuoc.csv'); n = n[n.mat_hang == 'Sắt thép các loại']; p = n.nam*100+n.thang; tq = n.nuoc.eq('CHND Trung Hoa')
for a, b, c in ((202508, 202604, 'som'), (202605, 202609, 'gan_day')):
    i = p.between(a, b); ghi('S_phan_tq_'+c, 100*n.luong[i & tq].sum()/n.luong[i].sum(), '% số tấn thép nhập', 'Trung Quốc trong các nước có trong biểu'+T, f'{a}–{b}', int(p[i].nunique()))
k = json.loads((B/'ket-qua.json').read_text()); k['so'] = [x for x in k['so'] if not x['id'].startswith('S_')]+so[n0:]
(B/'ket-qua.json').write_text(json.dumps(k, ensure_ascii=False, indent=1))
