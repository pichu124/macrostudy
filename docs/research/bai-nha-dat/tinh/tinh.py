"""Ví dụ khoản vay mua nhà hết ưu đãi trong 2027. Chạy: python3 tinh.py -> ../ket-qua.json"""
import json
from pathlib import Path
G = 1000.0  # triệu đồng
def deu(no, lai, thang):
    i = lai / 1200
    return no * i / (1 - (1 + i) ** -thang)
def con(no, lai, tra, thang):
    for _ in range(thang): no = no * (1 + lai / 1200) - tra
    return no
so = []
def them(id, v, dv, cach, le=2, ghi=None):
    d = dict(id=id, gia_tri=round(v, le), don_vi=dv, cach=cach, ky='ví dụ, 2025–2027', n=1, khong_chac=None, dung_ket_noi=False)
    if ghi: d['ghi_chu'] = ghi
    so.append(d); return v
CT = 'Tiền trả = Nợ × i / (1 − (1+i)^−n), i = lãi năm/12, n = số tháng còn lại. '
A = deu(G, 6.3, 240); D = con(G, 6.3, A, 24)
them('nd_dau', A, 'triệu đồng/tháng', CT + 'Nợ 1.000 triệu, 6,3%/năm, 240 tháng, trả đều')
them('nd_no_con', D, 'triệu đồng', 'Nợ còn lại sau 24 tháng: mỗi tháng nợ × (1+i) − tiền trả', 0)
for ten, l in (('10', 10), ('12', 12), ('143', 14.3)):
    B = deu(D, l, 216)
    them(f'nd_sau_{ten}', B, 'triệu đồng/tháng', CT + f'Nợ nd_no_con, {l}%/năm, 216 tháng còn lại'.replace('.', ','))
    them(f'nd_them_{ten}', B - A, 'triệu đồng/tháng', f'nd_sau_{ten} − nd_dau')
    them(f'nd_tang_{ten}', 100 * (B / A - 1), '%', f'nd_sau_{ten} / nd_dau − 1', 0)
# Kiểu trả thứ hai: gốc chia đều, lãi tính trên nợ còn lại
g = G / 240; no24 = G - 23 * g; no25 = G - 24 * g
them('nd_goc_deu_truoc', g + no24 * 6.3 / 1200, 'triệu đồng/tháng', 'Gốc 1.000/240 + lãi 6,3%/12 trên nợ còn lại, tháng 24')
them('nd_goc_deu_sau', g + no25 * 14.3 / 1200, 'triệu đồng/tháng', 'Gốc 1.000/240 + lãi 14,3%/12 trên nợ còn lại, tháng 25')
# Kiểu trả thứ ba: đang được hoãn gốc, chỉ trả lãi
them('nd_hoan_truoc', G * 6.3 / 1200, 'triệu đồng/tháng', 'Chỉ trả lãi: 1.000 × 6,3%/12')
them('nd_hoan_sau', G * 14.3 / 1200, 'triệu đồng/tháng', 'Chỉ trả lãi: 1.000 × 14,3%/12')
Path(__file__).resolve().parent.parent.joinpath('ket-qua.json').write_text(json.dumps(dict(phuong_phap_sha256=None, so=so), ensure_ascii=False, indent=1))
for x in so: print(x['id'], x['gia_tri'], x['don_vi'])
