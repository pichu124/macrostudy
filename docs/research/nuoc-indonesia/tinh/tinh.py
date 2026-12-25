"""Phép tính đơn giản cho trang Indonesia: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('rupiah_2025', round(d['rupiah_usd|2025']), 'rupiah/USD', 'bình quân năm, Ngân hàng Thế giới', '2025')
ghi('id_ngan_sach_2026', d['ngan_sach_gdp|2026'], '% GDP', 'dự báo của IMF', '2026')
ghi('id_no_cong_2026', d['no_cong_gdp|2026'], '% GDP', 'dự báo của IMF', '2026')
ghi('chenh_dang_thu', d['thue_my_dang_thu|VN']-d['thue_my_dang_thu|ID'], 'điểm phần trăm', 'thuế Việt Nam trừ thuế Indonesia', 'từ 24/7/2026')
ghi('chenh_de_xuat', d['thue_my_de_xuat|VN']-d['thue_my_de_xuat|ID'], 'điểm phần trăm', 'mức đề xuất tối đa của Việt Nam trừ của Indonesia', '11/2026')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
