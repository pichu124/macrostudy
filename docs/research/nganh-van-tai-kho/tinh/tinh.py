"""Các phép nhân, chia đơn giản của bài. Chạy: python3 tinh/tinh.py. Đầu vào ghi mã nguồn ở từng dòng."""
import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
DIESEL, TANG = 22357, 2400          # gia-xang-cpi/x60; gia-xang-cpi/x61 (đề xuất)
D_THANG2, D_THANG4 = 19279, 45780   # vt07 (cuối tháng 2/2026); vt08 (6/4/2026)
XANG_TANG = 1900                    # gia-xang-cpi/x61 (đề xuất, phương án 1)
KM, L_KM = 8000, 0.39               # KM là GIẢ ĐỊNH; 0,39 là giữa khoảng 0,38–0,40 ở vt09
KM_SHIP, NGAY, L_100 = 100, 26, 2.0 # cả ba là GIẢ ĐỊNH
lit = KM * L_KM
so = []
def them(i, v, dv, cach, ky='ví dụ, đầu 2027'):
    so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
them('vt_lit', round(lit), 'lít/tháng', '8.000 km (giả định) × 0,39 lít/km')
them('vt_dau_nay', round(lit*DIESEL/1e6, 1), 'triệu đồng/tháng', 'vt_lit × 22.357 đồng', 'giá 24/12/2026')
them('vt_tang_thue', round(lit*TANG/1e6, 1), 'triệu đồng/tháng', 'vt_lit × 2.400 đồng (mức tăng Bộ Tài chính ước, mới đề xuất)')
them('vt_soc', round(lit*(D_THANG4-D_THANG2)/1e6, 1), 'triệu đồng/tháng', 'vt_lit × (45.780 − 19.279) đồng', 'cuối tháng 2 tới 6/4/2026')
them('vt_gap', round((D_THANG4-D_THANG2)/TANG, 1), 'lần', '(45.780 − 19.279) / 2.400', '2026 so với đề xuất 2027')
them('vt_pt_dau', round(TANG/DIESEL*100, 1), '%', '2.400 / 22.357')
them('vt_pt_thap', round(TANG/DIESEL*30, 1), '% chi phí', '2.400 / 22.357 × 30%, nhiên liệu chiếm 30% giá thành')
them('vt_pt_cao', round(TANG/DIESEL*40, 1), '% chi phí', '2.400 / 22.357 × 40%, nhiên liệu chiếm 40% giá thành')
them('vt_ship', round(KM_SHIP*NGAY*L_100/100*XANG_TANG/1000), 'nghìn đồng/tháng', '100 km × 26 ngày × 2 lít/100 km (đều là giả định) × 1.900 đồng')
them('vt_duong_bo', round(2409.8/3184.8*100, 1), '%', '2.409,8 / 3.184,8 triệu tấn (vt01, vt02)', '11 tháng 2026')
(B/'ket-qua.json').write_text(json.dumps({'phuong_phap_sha256': None, 'so': so}, ensure_ascii=False, indent=1), 'utf-8')
for x in so: print(x['id'], x['gia_tri'], x['don_vi'])
