"""Phép tính đơn giản cho trang Ấn Độ: chạy từ thư mục nào cũng được."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
d = {r['chi_so'] + '|' + r['ky']: float(r['gia_tri']) for r in csv.DictReader(open(B/'du-lieu/so-goc.csv'))}
so = []
def ghi(i, v, dv, cach, ky): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
ghi('rupee_18_12', d['rupee_usd|2026-12-18'], 'rupee/USD', 'Fed H.10', '18/12/2026')
ghi('rupee_dinh', d['rupee_usd|2026-05-20'], 'rupee/USD', 'ngày rupee yếu nhất năm trong bảng Fed H.10', '20/5/2026')
ghi('usd_tang_so_rupee', round((d['rupee_usd|2026-12-18']/d['rupee_usd|2025-12-31']-1)*100, 1), '%', 'giá USD tính bằng rupee 18/12/2026 chia cuối 2025, trừ 1', '31/12/2025-18/12/2026')
ghi('in_ngan_sach_2026', d['ngan_sach_gdp|2026'], '% GDP', 'dự báo của IMF', 'năm tài khóa 2026')
ghi('in_no_cong_2026', d['no_cong_gdp|2026'], '% GDP', 'dự báo của IMF', 'năm tài khóa 2026')
ghi('phan_dau_nga', round(d['dau_nga|2026-07']/d['dau_nhap|2026-07']*100), '%', 'dầu Nga chia tổng dầu thô nhập', '7/2026')
ghi('gao_viet_dat_hon', d['gao_viet|2026-11']-d['gao_an|2026-11'], 'USD/tấn', 'gạo 5% tấm Việt Nam trừ Ấn Độ', '11/2026')
ghi('chenh_de_xuat', d['thue_my_de_xuat|VN']-d['thue_my_de_xuat|IN'], 'điểm phần trăm', 'mức đề xuất tối đa của Việt Nam trừ của Ấn Độ', '11/2026')
json.dump({'phuong_phap_sha256': None, 'so': so}, open(B/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
