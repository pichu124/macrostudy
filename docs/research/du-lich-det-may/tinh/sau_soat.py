"""Thêm sau khi soát (25/12/2026), chạy sau d_tinh.py. Chỉ dùng để hạ bậc."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
k = json.loads((B/'ket-qua.json').read_text()); S = [x for x in k['so'] if not x['id'].startswith('S_')]
def t(id, v, dv, cach, ky): S.append(dict(id=id, gia_tri=round(v, 3), don_vi=dv, cach=cach+'; thêm sau khi soát', ky=ky, n=1, khong_chac=None, dung_ket_noi=False)); print(id, round(v, 3))
T = {(r['ky'], r['nuoc']): float(r['luot']) for r in csv.DictReader(open(B/'du-lieu/khach_thang.csv'))}; n = 'Liên bang Nga'
t('S_nga_truoc_bay', (T['2025-01', n]+T['2025-02', n])/(T['2024-01', n]+T['2024-02', n]), 'lần', 'khách Nga hai tháng đầu 2025 so cùng kỳ, trước khi chuyến bay thuê trở lại', '1–2/2025')
for r in csv.reader(open(B/'du-lieu/khach_nam.csv')):
    if r[0] == 'Russian' and r[1] in ('2019', '2024', '2025'): t('S_nga_'+r[1], float(r[2]), 'nghìn lượt', 'khách Nga cả năm, niên giám', r[1])
k['so'] = S; (B/'ket-qua.json').write_text(json.dumps(k, ensure_ascii=False, indent=1))
