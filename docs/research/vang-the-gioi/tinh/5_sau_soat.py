"""Các số thêm sau khi có người soát (25/12/2026); không nằm trong kế hoạch ghi trước, không dùng chấm bậc."""
import json
from pathlib import Path
import pandas as pd
G = Path(__file__).resolve().parents[1]
v = pd.read_csv(G/'du-lieu/thang.csv', index_col=0)['vang'].dropna()
v.index = v.index.astype(str)
k = json.load(open(G/'ket-qua.json')); co = {x['id']: x for x in k['so']}
r3 = (v.shift(-2)/v.shift(1) - 1).dropna()
moi = {
    'S_9_11_2008': (100*(v['2008-11']/v['2008-09'] - 1), '%', 'giá vàng, 9 tới 11/2008', None),
    'S_9_2008_3_2009': (100*(v['2009-03']/v['2008-09'] - 1), '%', 'giá vàng, 9/2008 tới 3/2009', None),
    'S_nen_3_thang': (100*(r3 > 0).mean(), '% số quãng', 'mọi quãng ba tháng, đếm giống các đợt hoảng loạn', len(r3)),
    'A_2022_2026_d_95_thap': (co['A_2022_2026_d']['khong_chac']['thap'], '% giá vàng / +1% USD rộng', 'đầu dưới khoảng 95% của A_2022_2026', None),
}
k['so'] = [x for x in k['so'] if x['id'] not in moi] + [
    dict(id=i, gia_tri=round(g, 3), don_vi=d, cach=c, ky='', n=n, khong_chac=None, dung_ket_noi=False, ghi_chu='Thêm sau khi soát')
    for i, (g, d, c, n) in moi.items()]
json.dump(k, open(G/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
