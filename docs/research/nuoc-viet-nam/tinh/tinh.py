"""Tính vài số nhỏ cho trang Việt Nam. Chạy: python3 tinh.py"""
import csv, json
from pathlib import Path
G = Path(__file__).resolve().parent.parent
def cuoi(t):
    r = [x for x in csv.reader(open(G/'du-lieu'/(t+'.csv'))) if x and x[0][:2] == '20'][-1]
    return r[0], float(r[1])
def so(i, v, dv, cach, ky): return dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False)
k, v = cuoi('vn_cpi_mom')
R = [so('vn_cpi_thang', v, '% so với tháng trước', 'chép từ dulieu/vn_cpi_mom.csv, nguồn Cục Thống kê', k),
     so('vn_gia_ban_usd', 26150, 'đồng/USD', 'giá bán USD của Vietcombank, chép từ cách tính của ty-gia-usd-vnd/S_vcb_2026', '2026-12-25'),
     so('vn_gui_tru_gia', round(6.38-4.44, 1), 'điểm phần trăm', 'lãi tiền gửi mới bình quân 6,38 (lai-suat-viet-nam/l10) trừ CPI bình quân 11 tháng 4,44 (vn02)', '2026')]
json.dump({'phuong_phap_sha256': None, 'so': R}, open(G/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
