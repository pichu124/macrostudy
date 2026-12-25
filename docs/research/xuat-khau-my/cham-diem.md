# Chấm độ tin cậy, thẻ 9 (vn-xuat-khau-my)

Chấm ngày 25/12/2026 theo mục 4.3 của bản thiết kế. Hướng và mức độ chấm riêng. Phép có mã `X_` nghĩ ra sau khi đã xem số, không dùng để lên bậc. Sửa cùng ngày sau lượt soát độc lập: hướng của sức mua hạ từ vừa xuống thấp, bỏ con số mức độ, "hiện nay" từ đúng thành đang xét.

| Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|
| Thuế Mỹ lên hàng Việt Nam (−) | rất thấp | để trống | đang xét |
| Sức mua hàng hóa của người Mỹ (+) | thấp | để trống | đang xét |
| Đầu tư máy tính, AI ở Mỹ (+) | thấp | thấp | đúng |

## 1. Thuế Mỹ (−)

| Mục | Ghi |
|---|---|
| Loại bằng chứng | Sự kiện có nhóm so sánh: cùng mặt hàng sang Mỹ và sang EU, Nhật, Hàn, Úc (`T1_P_chiu_thue`) |
| Khởi điểm, trần | vừa, trần cao |
| Trừ | Phép chính ra ngược dấu, +12,2% (−0,4 tới +38,9), nên theo luật ghi trước thì "không được ủng hộ": trừ một bậc còn thấp. Nước giả `G2_eu` hỏng, +10,7% (0,9 tới 25,6): phép so không sạch, trừ thêm một bậc còn rất thấp |
| Cộng | Không. Bằng chứng nước ngoài đúng dấu (e18, e19) khởi điểm vừa, trừ một bậc còn thấp; không đủ kéo lên khi số Việt Nam đi ngược |
| Hướng | **rất thấp** |
| Mức độ | **để trống**: khoảng sai số chứa 0, và số đo là tác động gộp cả đơn hàng chuyển từ Trung Quốc |
| Hiện nay | **đang xét**: 8–9/2026 phần hơn còn +5,3% (−8,3 tới 17,8, `T1_P4_chiu_thue`), hẹp lại nhưng chưa đổi dấu |

Ngày giả `G1_chiu_thue` qua (+1,0%, −5,0 tới 14,2). Quý 1/2025, trước thuế, phần hơn đã 11,0% (`X_quy1_2025_chiu_thue`), nên cũng không được kể là thuế làm hàng Việt Nam hơn. Gỗ và thủy sản thua là nhìn từng mặt hàng sau khi có kết quả, không cộng bậc.

## 2. Sức mua hàng hóa của người Mỹ (+)

| Mục | Ghi |
|---|---|
| Loại bằng chứng | Mô hình thống kê, 93 quý 2002–2025 (`T4_chinh`), chỉ giải thích khoảng 5% biến động (`X_r2_suc_mua`) |
| Khởi điểm, trần | thấp, trần vừa |
| Cộng | Không. Phép ghi trước qua về dấu (1,57; 0,69 tới 2,46) nhưng nhờ hai cú sốc: bỏ 2008–2010 và 2020–2021 còn 1,53 (−1,50 tới 4,57, `X_bo_hai_cu_soc`); riêng 2010–2019 là 0,91 (−1,89 tới 3,71). `G3_nam_sau` qua (0,65; −1,54 tới 2,84) phần lớn vì khoảng quá rộng. e36, e37 là lời nói, không phải số đo |
| Trừ | Không trừ xuống rất thấp: dấu dương ở mọi cách tính. Năm 2023 đi ngược (`T4_dot_2023_*`), đã nêu trong thẻ |
| Hướng | **thấp** |
| Mức độ | **để trống**: con số dựa vào vài đợt rất khác nhau |
| Hiện nay | **đang xét**: quý 3/2026 tiêu dùng +2,8%, xuất khẩu tăng, nhưng mức tăng chủ yếu là máy tính nên không kiểm được riêng sức mua |

## 3. Đầu tư máy tính, AI ở Mỹ (+)

| Mục | Ghi |
|---|---|
| Loại bằng chứng | Mô hình thống kê, 23 quý (`T3_hoiquy_my`), kèm so máy tính với điện thoại (`T3_P`) |
| Khởi điểm, trần | thấp, trần vừa. Không lấy khởi điểm "có nhóm so sánh" vì chỉ có một cặp mặt hàng |
| Cộng | Không. Bản trước cộng một bậc nhờ e26; soát chéo 14 thẻ thấy các thẻ khác không cộng nhận định của cơ quan, và e26 chỉ mô tả số thương mại, nên bỏ. Phép thử ghi trước cũng qua, nhưng hướng đã đoán được trước khi tính nên không tính là lý do |
| Trừ | Không trừ, nhưng nêu: máy tính sang nước khác cũng tăng theo (`T3_hoiquy_nuoc_khac` 0,49, và e27); phần riêng của Mỹ chỉ 0,27 (−0,09 tới 0,64, `X_ai_rieng_my`), nên một phần là nhu cầu toàn cầu; có thể là nhà máy chuyển từ Trung Quốc; số đầu tư của Mỹ có thể tính một phần từ hàng nhập |
| Hướng | **thấp** |
| Mức độ | **thấp**: 0,5–1,0 là khoảng 95% của phép hồi quy ghi trước (`T3_hoiquy_my`), nhưng cách ghi khoảng này chọn sau khi thấy số; mẫu nhỏ; dừng ở 2025 thì ra 0,98 (`X_ai_toi_2025`) |
| Hiện nay | **đúng**: quý 3/2026 đầu tư +73,5%, máy tính sang Mỹ +50,1% |

## Phép đã chạy mà không đưa vào thẻ
`T1_P_bo_*`, `T1_P_goc_2023`, `X_P_bo_do_choi` (6,6%, −2,7 tới 19,7), hàng Mục 232 (`X_P_thep` −13,1; `X_P_day_dien` +73,8): đều ở `ket-qua.json`. Bỏ đồ chơi thì phần hơn giảm một nửa, khoảng vẫn chứa 0. Bỏ gỗ (dòng này lẫn hàng Mục 232, không tách được) thì phần hơn là 18,4% (`T1_P_bo_hang_go`). Bỏ 2008–2009 đúng như phương pháp ghi: 1,34 (0,12 tới 2,56, `T4_bo_2008_2009`); lần đầu mã bỏ nhầm 2008–2010.
