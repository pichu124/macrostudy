"""Tính các số của bài. Chạy: python3 tinh/tinh.py (từ đâu cũng được). Ghi ket-qua.json."""
import csv, json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
so = []
def ghi(i, v, dv, cach, ky, n=1, kc=None): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach + (f'. {kc}' if kc else ''), ky=ky, n=n, khong_chac=None, dung_ket_noi=False))
# 1. Khách theo tháng, trích từ du-lich-det-may/du-lieu/khach_thang.csv (Cục Thống kê). Tháng 11/2026 là số ước tính.
K = {(r['ky'], r['nuoc']): int(r['luot']) for r in csv.DictReader(open(B/'du-lieu/khach_thang_trich.csv'))}
TQ, HQ, NG, AD, T = 'CHND Trung Hoa', 'Hàn Quốc', 'Liên bang Nga', 'Ấn Độ', 'TỔNG SỐ'
for ma, n in (('tq', TQ), ('han', HQ), ('nga', NG), ('an', AD)):
    ghi(f'dk_{ma}_t11', round((K['2026-11', n]/K['2025-11', n]-1)*100, 1), '%', 'khách tháng 11/2026 (ước tính) chia tháng 11/2025, trừ 1', '11/2026 so 11/2025', 1, 'Một tháng, số ước tính')
tru = lambda k: K[k, T]-K[k, TQ]-K[k, HQ]
ghi('dk_tru_hai', round((tru('2026-11')/tru('2025-11')-1)*100, 1), '%', 'tổng khách trừ Trung Quốc, Hàn Quốc; tháng 11/2026 (ước tính) chia tháng 11/2025, trừ 1', '11/2026 so 11/2025', 1, 'Một tháng, số ước tính')
ghi('dk_cam_t11', round((K['2026-11', 'Cam-pu-chia']/K['2025-11', 'Cam-pu-chia']-1)*100, 1), '%', 'như dk_tq_t11', '11/2026 so 11/2025', 1, 'Một tháng, số ước tính')
nam = [f'2026-{m:02d}' for m in range(1, 12)]
tong = lambda n: sum(K[k, n] for k in nam)
ghi('dk_ba_nuoc', round((tong(TQ)+tong(HQ)+tong(NG))/tong(T)*100, 1), '%', '(Trung Quốc + Hàn Quốc + Nga) ÷ tổng khách quốc tế', '1–11/2026', 11)
ghi('dk_an_phan', round(tong(AD)/tong(T)*100, 1), '%', 'khách Ấn Độ ÷ tổng khách quốc tế', '1–11/2026', 11)
# 2. Cần tăng bao nhiêu để đạt mục tiêu 2027, GIẢ ĐỊNH tháng 12/2026 bằng tháng 12/2025
ca_nam = tong(T) + K['2025-12', T]
ghi('dk_ca_nam_gia_dinh', round(ca_nam/1e6, 1), 'triệu lượt', '11 tháng 2026 + tháng 12/2025; giả định, chưa phải số công bố', '2026')
ghi('dk_can_tang_thap', round((28e6/ca_nam-1)*100), '%', '28 triệu ÷ dk_ca_nam_gia_dinh − 1; dk05', '2027 so 2026')
ghi('dk_can_tang_cao', round((29e6/ca_nam-1)*100), '%', '29 triệu ÷ dk_ca_nam_gia_dinh − 1; dk05', '2027 so 2026')
# 3. Homestay, GIẢ ĐỊNH thu 2 tỷ đồng/năm, chỉ cho thuê phòng, thuế tính theo doanh thu (triệu đồng)
D, N = 2000, 1000
g26, g27, tn = D*.05*.8, D*.05, (D-N)*.02*.7
ghi('dk_thue_2026', round(g26+tn), 'triệu đồng/năm', '2.000 × 5% × (1 − 20%) + (2.000 − 1.000) × 2% × (1 − 30%); dk12, dk13, nganh-quan-an/qa12, qa17, qa18', '2026')
ghi('dk_thue_2027', round(g27+tn), 'triệu đồng/năm', '2.000 × 5% + (2.000 − 1.000) × 2% × (1 − 30%)', '2027')
ghi('dk_thue_them', round(g27-g26), 'triệu đồng/năm', 'dk_thue_2027 − dk_thue_2026', '2027 so 2026')
ghi('dk_thue_them_pct', round((.05-.05*.8)*100, 1), '% doanh thu', '5% − 5% × 80%', '2027 so 2026')
# 4. Phòng giá niêm yết đã gồm thuế, GIẢ ĐỊNH 1.080.000 đồng/đêm, nơi nộp thuế theo cách khấu trừ
P = 1080000
ghi('dk_phong_moi', round(P/1.08*1.10), 'đồng/đêm', '1.080.000 ÷ 1,08 × 1,10', 'từ 1/1/2027')
ghi('dk_phong_giu_gia', round(P/1.08 - P/1.10, -3), 'đồng/đêm', 'giữ giá niêm yết: 1.080.000 ÷ 1,08 − 1.080.000 ÷ 1,10, làm tròn nghìn', 'từ 1/1/2027')
# 5. Giá điện hạ áp, giờ bình thường, cơ sở lưu trú du lịch so với cửa hàng
ghi('dk_dien_re', round((1-1966/3089)*100), '%', '1 − 1.966 ÷ 3.089; dk14, dk15', 'từ 1/11/2026')
(B/'ket-qua.json').write_text(json.dumps({'phuong_phap_sha256': None, 'so': so}, ensure_ascii=False, indent=1), 'utf-8')
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
