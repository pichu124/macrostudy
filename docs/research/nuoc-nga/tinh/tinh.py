"""Phép tính đơn giản cho trang Nga: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('rup_thang_9', round(d['thue_huong_duong_rup']/d['thue_huong_duong_usd'], 1), 'rúp/USD', 'suy ra từ một khoản tiền Tân Hoa Xã ghi bằng cả rúp và USD; không phải tỷ giá niêm yết', '21/9/2026')
ghi('phan_khach_nga', round(d['khach_nga']/d['khach_tong']*100, 1), '%', 'khách Nga chia tổng khách nước ngoài', '1-11/2026')
ghi('phan_buon_ban_nga', round(d['buon_ban_nga']/d['buon_ban_tong']*100, 1), '%', 'buôn bán hai chiều với Nga chia tổng xuất nhập khẩu Việt Nam', '1-10/2026')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
