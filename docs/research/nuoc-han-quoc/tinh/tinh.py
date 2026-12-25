"""Phép tính đơn giản cho trang Hàn Quốc: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
w = lambda k: d['won_usd|' + k]
ghi('kr_won_2026', round((w('2025-12-31')/w('2026-12-18')-1)*100, 1), '%', 'tỷ giá cuối 2025 chia tỷ giá 18/12/2026, trừ 1', '31/12/2025-18/12/2026')
ghi('kr_won_tu_thang7', round((w('2026-07-01')/w('2026-12-18')-1)*100, 1), '%', 'tỷ giá 1/7/2026 chia tỷ giá 18/12/2026, trừ 1', '1/7-18/12/2026')
ghi('kr_phan_chip_t3', round(d['xuat_chip|2026-03']/d['xuat_tong|2026-03']*100, 1), '% tổng xuất khẩu', 'xuất khẩu chip chia tổng xuất khẩu', '3/2026')
ghi('kr_vn_nhap_dien_tu', round(d['vn_nhap_dien_tu_han|2026-9T'], 1), 'tỷ USD', 'cộng 9 tháng, máy tính, điện tử và linh kiện nhập từ Hàn Quốc', '1-9/2026')
ghi('kr_vn_nhap_dien_tu_tang', round((d['vn_nhap_dien_tu_han|2026-9T']/d['vn_nhap_dien_tu_han|2025-9T']-1)*100, 1), '%', '9 tháng 2026 chia 9 tháng 2025, trừ 1', '1-9/2026')
ghi('kr_phan_khach', round(d['khach_han|2026-11T']/d['khach_tong|2026-11T']*100, 1), '% tổng khách', 'khách Hàn Quốc chia tổng khách quốc tế', '1-11/2026')
ghi('kr_khach_vn_so_thai', round(d['khach_han_den_vn|2026-7T']/d['khach_han_den_thai|2026-7T'], 1), 'lần', 'khách Hàn đến Việt Nam chia khách Hàn đến Thái Lan', '1-7/2026')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
