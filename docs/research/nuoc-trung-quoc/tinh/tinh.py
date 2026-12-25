"""Phép tính đơn giản cho trang Trung Quốc: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('cny_len_gia_2026', round((d['cny_usd|2025-12-31']/d['cny_usd|2026-12-18']-1)*100, 1), '%', 'tỷ giá cuối 2025 chia tỷ giá 18/12/2026, trừ 1', '31/12/2025-18/12/2026')
ghi('vn_ban_sang_tq', round(d['vn_nhap_tq|2026-11T']-d['vn_nhap_sieu_tq|2026-11T'], 2), 'tỷ USD', 'nhập khẩu trừ nhập siêu', '1-11/2026')
ghi('phan_nhap_tu_tq', round(d['vn_nhap_tq|2026-11T']/(d['vn_nhap_tu_lieu|2026-11T']+d['vn_nhap_tieu_dung|2026-11T'])*100, 1), '%', 'nhập từ Trung Quốc chia tổng nhập (tư liệu sản xuất cộng hàng tiêu dùng)', '1-11/2026')
ghi('phan_khach_tq', round(d['khach_tq|2026-11T']/d['khach_tong|2026-11T']*100, 1), '%', 'khách Trung Quốc chia tổng khách quốc tế', '1-11/2026')
ghi('ppi_2026_02', round(d['ppi|2026-02']-100, 1), '%', 'chỉ số so cùng tháng năm trước, trừ 100', '2/2026')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
