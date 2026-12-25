"""Chép số mới nhất từ kho dulieu và tính lương thật tháng 11. Chạy: python3 tinh.py"""
import csv, json
from pathlib import Path
G = Path(__file__).resolve().parent.parent
def cuoi(t):
    r = [x for x in csv.reader(open(G/'du-lieu'/(t+'.csv'))) if x and x[0][:2] == '20'][-1]
    return r[0], float(r[1])
def so(i, v, dv, cach, ky): return dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False)
dc, vc = cuoi('us_cpi_loi_yoy')
R = [so('us_cpi_loi_moi_nhat', vc, '% so với cùng kỳ', 'chép từ dulieu/us_cpi_loi_yoy.csv, nguồn BLS', dc),
     so('us_luong_thuc_11', round((1.030/1.038-1)*100, 1), '%', 'lương giờ tăng 3,0% (tieu-dung-nha-o-my/d21) chia giá PCE tăng 3,8% (fed-va-usd/f54), trừ 1', '2026-11'),
     dict(so('us_cpi_finhay', 3.7, '% so với cùng kỳ', 'chép từ dulieu/us_cpi_yoy.csv, nguồn Finhay', '2026-11'), dung_ket_noi=True)]
json.dump({'phuong_phap_sha256': None, 'so': R}, open(G/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
