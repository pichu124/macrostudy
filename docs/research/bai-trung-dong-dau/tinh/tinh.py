"""Cộng trừ nhân chia cho bài Trung Đông và dầu. Không ước lượng mới; số đầu vào ghi kèm mã thẻ."""
import json
from datetime import date
from pathlib import Path
S = []
def ghi(id, x, dv, cach, ky, kn=False, kc=None, note=None):
    S.append(dict(id=id, gia_tri=round(x, 4), don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=kc, dung_ket_noi=kn, **({'ghi_chu': note} if note else {})))
BRENT = 87.99                       # dulieu/brent.csv, 24/12/2026, theo Finhay
E5_PCT, E5_DONG, DO_PCT = 7.9, 1400, 6.3   # thẻ giá xăng, giá và thuế tháng 12/2026, cho Brent +10%
CPI = (0.38509, 0.47326)            # gia-xang-cpi/4B2_tu_11_2025_gia_tran, 4B2_tu_11_2025_F_yoy, cho xăng dầu +10%
len_ = (100/BRENT-1)*100
ghi('td_brent_24_12', BRENT, 'USD/thùng', 'số trong kho, theo Finhay', '2026-12-24', True)
ghi('td_len_100', len_, '%', '100 / 87,99 − 1', '2026-12-24', True)
ghi('td_e5_len_100_dong', len_/10*E5_DONG, 'đồng/lít', 'mức tăng Brent × 1.400 đồng cho mỗi 10%', 'giá và thuế tháng 12/2026', True, dict(thap=round(len_/10*E5_DONG*6.9/7.9), cao=round(len_/10*E5_DONG*8.9/7.9), kieu='sai số hệ số của thẻ'), note='Phép nhân, không phải dự báo; thuế và quỹ bình ổn đứng yên')
e5, do = len_/10*E5_PCT, len_/10*DO_PCT
ghi('td_e5_len_100_pct', e5, '%', 'mức tăng Brent × 7,9% cho mỗi 10%', 'giá và thuế tháng 12/2026', True)
ghi('td_diesel_len_100_pct', do, '%', 'mức tăng Brent × 6,3% cho mỗi 10%', 'giá và thuế tháng 12/2026', True)
ghi('td_cpi_len_100', (min(e5, do)*CPI[0]+max(e5, do)*CPI[1])/20, 'điểm % CPI', 'mức tăng xăng, diesel × 0,39 tới 0,47 điểm cho mỗi 10%; lấy giữa', 'giá và thuế tháng 12/2026', True,
    dict(thap=round(len_/10*5.2*CPI[0]/10, 4), cao=round(len_/10*8.9*CPI[1]/10, 4), kieu='gồm sai số hệ số xăng dầu của thẻ (E5 6,9–8,9%, diesel 5,2–7,4%) và hai hệ số CPI; sửa sau khi soát'), 'Chưa kể gas, giá lan sang hàng khác, thuế 2027')
ghi('td_ngay_toi_fed', (date(2026, 9, 16)-date(2026, 2, 28)).days, 'ngày', 'từ ngày nổ ra chiến sự tới lần Fed tăng đầu tiên', '28/2 – 16/9/2026')
json.dump({'phuong_phap_sha256': None, 'so': S}, open(Path(__file__).parents[1]/'ket-qua.json', 'w'), ensure_ascii=False, indent=1)
for s in S: print(s['id'], s['gia_tri'], s['khong_chac'])
