"""Phép tính đơn giản cho trang Đài Loan: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('tw_twd_2026', round((d['twd_usd|2025-12-31']/d['twd_usd|2026-12-18']-1)*100, 1), '%', 'tỷ giá cuối 2025 chia tỷ giá 18/12/2026, trừ 1; số âm là Đài tệ mất giá', '31/12/2025-18/12/2026')
ghi('tw_vn_nhap_tang', round((d['vn_nhap|2025']/d['vn_nhap|2024']-1)*100, 1), '%', 'nhập năm 2025 chia nhập năm 2024, trừ 1', '2025')
ghi('tw_vn_nhap_sieu', round((d['vn_nhap|2025']-d['vn_xuat|2025'])/1000, 1), 'tỷ USD', 'nhập trừ xuất của Việt Nam với Đài Loan', '2025')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
