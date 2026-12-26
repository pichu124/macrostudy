"""Các phép tính đơn giản của bài. Chạy: python3 tinh/tinh.py. Đầu vào ghi mã nguồn ở từng dòng."""
import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
# Báo giá mẫu, triệu đồng, chưa thuế. BA SỐ NÀY LÀ GIẢ ĐỊNH
VL, CONG, KHAC = 600, 300, 100
GIA = VL + CONG + KHAC
TANG_VL, TANG_CONG = 0.05, 0.20       # dien-tu-thep/K_gia_dau_vao_xay_dung_q3 (5,2%, làm tròn 5%); xd14
LAI_THAP, LAI_CAO = 8.4, 10.9         # lai-suat-viet-nam/l38, %/năm
NO, THANG = 300, 6                    # GIẢ ĐỊNH: khách nợ 300 triệu trong 6 tháng
so = []
def them(i, v, dv, cach, ky='ví dụ, đầu 2027'):
    so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
them('xd_vl', round(VL*TANG_VL), 'triệu đồng', '600 (giả định) × 5%')
them('xd_cong', round(CONG*TANG_CONG), 'triệu đồng', '300 (giả định) × 20%, mức một nhà thầu kể ở xd14')
them('xd_tong', round(VL*TANG_VL + CONG*TANG_CONG), 'triệu đồng', 'xd_vl + xd_cong')
them('xd_thue', round(GIA*(0.10-0.08)), 'triệu đồng', '1.000 × (10% − 8%), tính trên giá chưa thuế')
them('xd_lai_thap', round(NO*LAI_THAP/100*THANG/12, 1), 'triệu đồng', '300 × 8,4% × 6/12 (300 và 6 tháng là giả định)')
them('xd_lai_cao', round(NO*LAI_CAO/100*THANG/12, 1), 'triệu đồng', '300 × 10,9% × 6/12')
them('xd_cat', round(0.69/15.56*100, 1), '%', '0,69 / 15,56 triệu m³ (xd20)', '4/2026')
them('xd_noxh', round(176818/82470, 1), 'lần', '176.818 (xd27) / 82.470 (xd26)', '2027 so với dự kiến 2026')
them('xd_gn', round(872412.4/1115662.4*100, 1), '%', '872.412,4 (xd23) / 1.115.662,4 (xd46)', 'tới 17/12/2026')
(B/'ket-qua.json').write_text(json.dumps({'phuong_phap_sha256': None, 'so': so}, ensure_ascii=False, indent=1), 'utf-8')
for x in so: print(x['id'], x['gia_tri'], x['don_vi'])
