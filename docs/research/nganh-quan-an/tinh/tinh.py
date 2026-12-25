import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
so = []
def ghi(i, v, dv, cach, ky='ví dụ'): so.append(dict(id=i, gia_tri=v, don_vi=dv, cach=cach, ky=ky, n=1, khong_chac=None, dung_ket_noi=False))
# 1. Hộ quán ăn, doanh thu giả định 2 tỷ đồng/năm, không bán rượu bia, tính theo doanh thu (triệu đồng)
D, N = 2000, 1000
g26, g27, tn = D*.03*.8, D*.03, (D-N)*.015*.7
ghi('qa_gtgt_2026', round(g26, 1), 'triệu đồng/năm', '2.000 × 3% × (1 − 20%); qa14, qa17', '2026')
ghi('qa_gtgt_2027', round(g27, 1), 'triệu đồng/năm', '2.000 × 3%; qa14', '2027')
ghi('qa_tncn', round(tn, 1), 'triệu đồng/năm', '(2.000 − 1.000) × 1,5% × (1 − 30%); qa12, qa15, qa18', '2026 và 2027')
ghi('qa_tong_2026', round(g26+tn, 1), 'triệu đồng/năm', 'qa_gtgt_2026 + qa_tncn', '2026')
ghi('qa_tong_2027', round(g27+tn, 1), 'triệu đồng/năm', 'qa_gtgt_2027 + qa_tncn', '2027')
ghi('qa_them', round(g27-g26, 1), 'triệu đồng/năm', 'qa_gtgt_2027 − qa_gtgt_2026', '2027 so 2026')
ghi('qa_lai_hoa', round((D-N)*.015/.15, 1), 'triệu đồng/năm', 'Mức lãi mà hai cách tính thuế thu nhập bằng nhau: (2.000 − 1.000) × 1,5% ÷ 15%; giảm 30% áp dụng như nhau; qa15, qa19')
# 2. Suất ăn giả định 50.000 đồng, tỷ lệ chi phí lấy giữa khoảng của p46
P = 50000; con = P*(1-.375-.20-.10)
ghi('qa_suat_con', round(con), 'đồng/suất', '50.000 × (1 − 37,5% − 20% − 10%); giữa các khoảng của chi-phi-gia-thuc-pham/p46')
ghi('qa_suat_app', round(con-P*.25), 'đồng/suất', 'qa_suat_con − 50.000 × 25%; qa08')
ghi('qa_gia_app', round(P/.75, -2), 'đồng/suất', 'Giá trên ứng dụng để sau khi trừ 25% còn đúng 50.000: 50.000 ÷ 0,75, chưa tính thuế, hộp')
# 3. Thuế đồ uống, nếu nhà máy chuyển hết sang giá
ghi('qa_bia', round((170/165-1)*100, 1), '%', 'Giá đã có thuế tiêu thụ đặc biệt: (100+70) ÷ (100+65) − 1; giá trước thuế giữ nguyên', '2027 so 2026')
ghi('qa_nuoc_ngot', round((1.08*1.10/1.08-1)*100, 1), '%', 'Giá đã gồm mọi thuế: 1,08 (tiêu thụ đặc biệt) × 1,10 (giá trị gia tăng 2027) ÷ 1,08 (giá trị gia tăng 2026) − 1', '2027 so 2026')
# 4. Bảo hiểm khi đóng trên lương tối thiểu vùng I
ghi('qa_bh', round(390000*.215/1000), 'nghìn đồng/người/tháng', '(5.700.000 − 5.310.000) × 21,5%; gd12 và p58; chưa trừ mức đóng tai nạn lao động giảm từ 1/2/2027', '2027 so 2026')
# 5. Doanh thu bình quân mỗi điểm bán theo số của iPOS
ghi('qa_dt_quan', round(432700/329.2/6), 'triệu đồng/tháng', '432.700 tỷ ÷ 329.200 điểm ÷ 6 tháng; ho-gia-dinh-mam-non/h08 và qa01', '6 tháng 2026')
ghi('qa_dt_quan_doi', round((1.0655/(329.2/299.9)-1)*100, 1), '%', '1,0655 ÷ (329,2 ÷ 299,9) − 1; dùng số điểm bán cuối kỳ nên chỉ gần đúng', '6 tháng 2026 so cùng kỳ')
tb = lambda dau, cuoi: (dau + cuoi) / 2
ghi('qa_dt_quan_doi_bq', round((1.0655/(tb(329.2/.999, 329.2)/tb(299.9/.929, 299.9))-1)*100, 1), '%', 'như trên nhưng chia theo số quán bình quân đầu và cuối kỳ; nửa đầu 2025 số quán giảm 7,1%, nửa đầu 2026 giảm 0,1%', '6 tháng 2026 so cùng kỳ')
ghi('qa_bh_2', round((5700000*.213-5310000*.215)/1000), 'nghìn đồng/người/tháng', '5.700.000 × 21,3% − 5.310.000 × 21,5%; quỹ tai nạn lao động từ 0,5% xuống 0,3%, 1/2 tới 31/12/2027', '2027 so 2026')
ghi('qa_them_pct', round((.03-.03*.8)*100, 1), '% doanh thu', '3% − 3% × 80%; qa14, qa17', '2027 so 2026')
(B/'ket-qua.json').write_text(json.dumps({'phuong_phap_sha256': None, 'so': so}, ensure_ascii=False, indent=1))
for s in so: print(s['id'], s['gia_tri'], s['don_vi'])
