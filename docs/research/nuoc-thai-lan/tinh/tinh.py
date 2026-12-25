"""Phép tính đơn giản cho trang Thái Lan: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('th_baht_2026', round((d['baht_usd|2025-12-31']/d['baht_usd|2026-12-18']-1)*100, 1), '%', 'tỷ giá cuối 2025 chia tỷ giá 18/12/2026, trừ 1', '31/12/2025-18/12/2026')
ghi('th_lai_suat', round(d['lai_suat|dau-2026']+d['giam_cong_don|dau-2026']-d['giam_cong_don|2026-04'], 2), '%/năm', 'mức 1,25 khi đã giảm cộng dồn 1,25 điểm; tới 4/2026 giảm cộng dồn 1,5 điểm', '4/2026')
ghi('th_hon_khach_2019', round(d['khach_thai|2019']-d['khach_vn|2019'], 1), 'triệu lượt', 'khách tới Thái Lan trừ khách tới Việt Nam', '2019')
ghi('th_hon_khach_2026', round(d['khach_thai|2026-10T']-d['khach_vn|2026-10T'], 1), 'triệu lượt', 'khách tới Thái Lan trừ khách tới Việt Nam', '1-10/2026')
ghi('th_vn_nhap_sieu', round(d['vn_nhap_thai|2025']-d['vn_xuat_thai|2025'], 1), 'tỷ USD', 'nhập khẩu trừ xuất khẩu với Thái Lan', '2025')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
