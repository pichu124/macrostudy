import json
from pathlib import Path
B = Path(__file__).resolve().parent.parent
K = 'https://luatvietnam.vn/dat-dai/luat-kinh-doanh-bat-dong-san-2026-so-48-2026-qh16-459489-d1.html'
N = 'https://luatvietnam.vn/dat-dai/luat-nha-o-2026-so-56-2026-qh16-459284-d1.html'
D = 'https://luatvietnam.vn/dat-dai/luat-dat-dai-2026-so-47-2026-qh16-459283-d1.html'
C = 'https://luatvietnam.vn/dat-dai/luat-nha-o-2023-so-27-2023-qh15-284800-d1.html'
T = 'https://thanhnien.vn/ngan-hang-tang-manh-lai-suat-cho-vay-mua-nha-185251210220824917.htm'
V = 'https://thanhnien.vn/bo-xay-dung-gia-chung-cu-ha-noi-giam-trung-binh-123-trieu-m2-185260821112137523.htm'
QH = 'Quốc hội'; M = 'từ 1/7/2027'
R = [
 ('nd01', 'Chủ đầu tư không được thu tiền dưới mọi hình thức trước khi nhà đủ điều kiện bán', 'Chủ đầu tư không được thu tiền dưới mọi hình thức để bảo đảm việc ký kết hợp đồng mua bán, thuê mua, chuyển nhượng bất động sản trước khi bất động sản', K, M, 'Điều 10 khoản 4 Luật 48/2026/QH16', QH, 'Không nói tới bên môi giới thu hộ; mức phạt nằm ở văn bản khác.', 'lvn_kdbds48'),
 ('nd03', 'Hợp đồng ký theo luật cũ tiếp tục theo luật cũ', 'Hợp đồng kinh doanh bất động sản đã được xác lập theo Luật số 66/2014/QH13 , Luật số 29/2023/QH15 thì tiếp tục thực hiện theo Luật số 66/2014/QH13 , Luật số 29/2023/QH15', K, M, 'Điều 63 khoản 6 Luật 48/2026/QH16', QH, 'Phần sửa đổi, bổ sung hợp đồng từ ngày luật có hiệu lực phải theo luật mới.', 'lvn_kdbds48'),
 ('nd04', 'Nhà ở xã hội sau 5 năm chỉ được bán lại cho người thuộc diện được mua', 'được bán lại nhà ở này cho đối tượng thuộc trường hợp được mua nhà ở xã hội theo quy định của Luật này nếu đã được cấp Giấy chứng nhận', N, M, 'Điều 68 khoản 1 điểm e Luật 56/2026/QH16', QH, 'Không nói giá bán lại sau 5 năm.', 'lvn_nhao56'),
 ('nd05', 'Luật Nhà ở 2023: sau 5 năm được bán nhà ở xã hội theo cơ chế thị trường', 'bên mua nhà ở xã hội được bán lại nhà ở này theo cơ chế thị trường cho đối tượng có nhu cầu nếu đã được cấp Giấy chứng nhận', C, 'tới 30/6/2027', 'Điều 89 khoản 1 điểm e Luật 27/2023/QH15', QH, 'Đã rà các luật sửa đổi 2024 và 2025, không thấy sửa điều này; riêng Luật 43/2024 chưa mở toàn văn.', 'nhao27'),
 ('nd06', 'Người đã mua nhà ở xã hội mà tới 1/7/2027 chưa bán lại thì theo luật mới', 'mà đến ngày Luật này có hiệu lực thi hành chưa bán lại thì việc bán lại được thực hiện theo quy định của Luật này', N, M, 'Điều 129 khoản 6 điểm b Luật 56/2026/QH16', QH, 'Chính phủ còn quy định chi tiết điều khoản chuyển tiếp.', 'lvn_nhao56'),
 ('nd07', 'Cá nhân xây nhà nhiều căn hộ để cho thuê theo quy định xây dựng, kèm điều kiện phòng cháy và đường cho xe chữa cháy', 'Nhà ở nhiều tầng nhiều căn hộ của cá nhân để cho thuê thì việc đầu tư xây dựng thực hiện theo quy định của pháp luật về xây dựng và các quy định sau đây', N, M, 'Điều 30 khoản 1 Luật 56/2026/QH16; điểm a, b nêu phòng cháy và đường giao thông', QH, 'Chính phủ còn quy định chi tiết; có thể đặt thêm ngưỡng.', 'lvn_nhao56'),
 ('nd08', 'Luật Nhà ở 2023: từ 20 căn cho thuê trở lên phải đủ điều kiện làm chủ đầu tư dự án', 'Nhà ở có từ 02 tầng trở lên và có quy mô từ 20 căn hộ trở lên để cho thuê', C, 'tới 30/6/2027', 'Điều 57 khoản 1 điểm b Luật 27/2023/QH15', QH, 'Đã rà các luật sửa đổi 2024 và 2025, không thấy sửa điều này; riêng Luật 43/2024 chưa mở toàn văn.', 'nhao27'),
 ('nd09', 'Căn hộ chung cư được cho thuê để ở hoặc lưu trú', 'Sử dụng căn hộ chung cư vào mục đích không phải để ở, trừ trường hợp cho thuê để ở hoặc lưu trú', N, M, 'Điều 3 khoản 5 điểm c Luật 56/2026/QH16, danh sách hành vi bị cấm', QH, 'Điều 13 còn đòi điều kiện an ninh, trật tự và Quy chế nhà chung cư.', 'lvn_nhao56'),
 ('nd10', 'Bảng giá đất theo luật mới áp dụng từ 1/1/2028', 'Bảng giá đất và hệ số điều chỉnh giá đất theo quy định của Luật này được ban hành để áp dụng từ ngày 01 tháng 01 năm 2028', D, 'từ 1/1/2028', 'Điều 109 khoản 4 Luật 47/2026/QH16', QH, 'Không cho biết giá đất sẽ cao hay thấp hơn.', 'lvn_datdai47'),
 ('nd11', 'Gói 2025 của Agribank: cố định 6,3% trong 18 tháng, hoãn gốc tới 5 năm', 'LS cố định 6,3% trong 18 tháng và miễn trả nợ gốc lên tới 5 năm', T, '2025, dừng cuối tháng 10', 'Báo khảo sát ngân hàng ngày 9/12/2025', 'Báo Thanh Niên', 'Không cho biết có bao nhiêu người vay gói này.', 'tn_251210'),
 ('nd12', 'Cuối 2025 có ngân hàng hết hạn mức nên khó giải ngân vay mua nhà', 'hồ sơ phải chờ vì "khó giải ngân ngay trong tháng 12" do NH đã hết room', T, '12/2025', 'Lời nhân viên một phòng giao dịch BIDV', 'Báo Thanh Niên', 'Một phòng giao dịch, cuối 2025; không đo được bao nhiêu giao dịch mất vì hết hạn mức.', 'tn_251210'),
 ('nd13', 'Quý 2/2026 cả nước khoảng 100.005 giao dịch nhà đất, bằng 63,7% cùng kỳ', 'Cả nước chỉ có khoảng 100.005 giao dịch bất động sản thành công, bằng 71,5% so với quý 1/2026 và bằng 63,7% so với cùng kỳ năm 2025', V, 'quý 2/2026', 'Báo thuật lại báo cáo của Bộ Xây dựng', 'Bộ Xây dựng, qua Thanh Niên', 'Số do địa phương báo cáo; không cho biết vì sao giảm.', 'tn_n50'),
 ('nd14', 'Quý 2/2026 đất nền 73.438 giao dịch, bằng 59,9% cùng kỳ', 'với 73.438 giao dịch thành công (bằng 67,4% so với quý 1/2026 và bằng 59,9% so với cùng kỳ năm 2025)', V, 'quý 2/2026', 'Báo thuật lại báo cáo của Bộ Xây dựng', 'Bộ Xây dựng, qua Thanh Niên', 'Số do địa phương báo cáo; không cho biết vì sao giảm.', 'tn_n50'),
]
Z = 'id khang_dinh trich_nguyen_van dia_chi giai_doan cach_lam nguon_goc khong_chung_minh tep_van_ban'.split()
o = []
for r in R:
    d = dict(zip(Z, r)); d.update(ngay_lay='2026-12-25', nuoc='Việt Nam', trang_thai='da_mo_nguon', tep_van_ban=f'van-ban/{r[-1]}.txt'); o.append(d)
(B/'bang-chung.json').write_text(json.dumps(o, ensure_ascii=False, indent=1))
