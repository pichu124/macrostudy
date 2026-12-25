# Cách đo, ghi trước khi tính

Hai thẻ: thẻ 18 "Chi phí của doanh nghiệp nhỏ, hộ kinh doanh" và thẻ 19 "Giá lương thực, thực phẩm". Tệp này viết xong và lấy mã SHA-256 trước khi chạy phép ước lượng đầu tiên. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước khi viết

Đây không phải phép thử mù. Trước khi viết tôi đã:

- gom và nhìn số thô: tỷ lệ doanh nghiệp chế biến báo chi phí và giá bán tăng, giảm của cả 26 quý (quý II/2020 tới quý III/2026); thấy hai dãy lên xuống cùng nhau và số dư giá bán luôn thấp hơn số dư chi phí;
- nhìn giá thực phẩm của 10 tỉnh ở các tháng 10/2020, 9/2024, 11/2025: nơi bão đi qua tăng nhiều hơn. Ba đợt này không còn mù. Đợt 10/2022 và 10/2025, cùng mọi tháng sau bão, chưa nhìn;
- đọc bình luận của Cục Thống kê về bão, dịch tả lợn, giá gạo, và câu "tăng dễ, giảm khó" của báo về hàng quán;
- thấy nhóm ăn uống ngoài gia đình tăng 6,15% từ 12/2025 tới 11/2026 trong khi thực phẩm giảm 0,68%.

Chưa chạy hồi quy nào, chưa tính hiệu số nào giữa hai nhóm tỉnh, chưa vẽ gạo thế giới với lương thực trong nước.

## 1. Câu hỏi

| Mã | Câu hỏi |
|---|---|
| Q1 | Bão, lũ lớn làm giá thực phẩm ở tỉnh bị ảnh hưởng cao hơn tỉnh không bị bao nhiêu điểm %, trong tháng đó và cộng dồn 1, 2, 3 tháng sau? |
| Q2 | Giá gạo thế giới (gạo Thái, USD/tấn) tăng 10% thì giá lương thực trong CPI Việt Nam tăng bao nhiêu % sau 6 tháng? |
| Q3 | Dịch tả lợn châu Phi: từng đợt, giá thịt lợn và nhóm thực phẩm đi thế nào? |
| Q4 | Nhóm ăn uống nặng bao nhiêu trong CPI và góp bao nhiêu vào CPI năm 2026? |
| Q5 | Giá nhiên liệu tăng 10% thì tỷ lệ doanh nghiệp báo chi phí tăng (trừ tỷ lệ báo giảm) đổi bao nhiêu điểm? |
| Q6 | Khi số dư chi phí tăng 10 điểm thì số dư giá bán tăng bao nhiêu điểm? |
| Q7 | Giá thực phẩm lên 1% và xuống 1% thì giá ăn uống ngoài gia đình đổi bao nhiêu? Hai chiều có khác nhau không? |
| Q8 | Quý có lương tối thiểu mới có nhiều doanh nghiệp báo chi phí tăng hơn hai quý kề bên không? |

## 2. Dữ liệu

`du-lieu/cpi_an_uong_3_nhom.csv`, `cpi_dia_phuong.csv`, `chi_phi_gia_ban_theo_quy.csv`, `thit_rau_gao_thang.csv`: Cục Thống kê. `gao_thai_imf.csv`: IMF qua DBnomics, dừng ở 6/2025. Giá nhiên liệu: `gop/kho/docs/research/gia-xang-cpi/du-lieu/nhien_lieu_cpi_thang.csv` (Cục Thống kê), chép sang `du-lieu/nhien_lieu.csv`. Tháng thiếu thì bỏ, không tự lấp.

## 3. Cách đo

**Q1.** Năm đợt, tỉnh bị ảnh hưởng chọn theo đường đi của bão và báo cáo thiệt hại, không theo giá:

| Đợt | Tháng 0 | Bị | Bỏ khỏi nhóm so |
|---|---|---|---|
| Lũ miền Trung 2020 | 10/2020 | Huế, Đà Nẵng | Khánh Hòa, Gia Lai |
| Bão Noru và lũ 2022 | 10/2022 | Huế, Đà Nẵng | – |
| Bão số 3 (Yagi) 2024 | 9/2024 | Hà Nội, Hải Phòng, Thái Nguyên | – |
| Bão số 10, 11 năm 2025 | 10/2025 | Hà Nội, Thái Nguyên | Huế, Đà Nẵng, Khánh Hòa, Gia Lai |
| Lũ miền Trung 2025 | 11/2025 | Huế, Đà Nẵng, Khánh Hòa, Gia Lai | Hà Nội, Thái Nguyên |

Hiệu số = bình quân nhóm bị trừ bình quân nhóm không bị, cộng dồn tháng 0 tới 0, 1, 2, 3. Kết quả gộp: bình quân năm đợt, mỗi đợt nặng như nhau. Khoảng không chắc: với từng đợt, tính cùng hiệu số đó ở mọi tháng khác không nằm trong vòng 3 tháng quanh đợt nào; rút ngẫu nhiên 10.000 lần để có phân bố của số gộp khi không có bão; khoảng 90% = số gộp cộng trừ phân vị 95% của trị tuyệt đối... tính ở mức 90%.

**Q2.** Hồi quy % tháng của nhóm lương thực theo % tháng của gạo Thái, trễ 0 tới 6, có biến mùa vụ theo tháng dương lịch và biến tháng Tết; sai số Newey–West 6 trễ. Cách chính: toàn kỳ. Cách phụ: trước và từ 2017; trễ 0–3; trễ 0–9.

**Q3, Q4.** Kể từng đợt, làm phép cộng. Không hồi quy.

**Q5.** Hồi quy số dư chi phí theo % thay đổi quý của chỉ số nhiên liệu (bình quân quý), trễ 0 và 1; sai số Newey–West 2 trễ. Cách phụ: hiệu quý so quý.

**Q6.** Hồi quy số dư giá bán theo số dư chi phí cùng quý. Cách chính: hiệu quý so quý. Cách phụ: mức. Thêm tỷ số đơn giản: tỷ lệ báo giá bán tăng chia tỷ lệ báo chi phí tăng.

**Q7.** Hồi quy % tháng của ăn uống ngoài theo phần tăng và phần giảm của thực phẩm, mỗi phần trễ 0 tới 3, thêm nhiên liệu trễ 0 tới 3, mùa vụ, Tết; Newey–West 6 trễ. Cách phụ: từ 2017; bỏ nhiên liệu.

**Q8.** Quý III/2022, quý III/2024, quý I/2026: số dư chi phí trừ bình quân quý trước và quý sau. Chỉ ba lần nên chỉ kể.

## 4. Phép thử phải ra số không

- Q1: hiệu số cộng dồn hai tháng trước bão; và cùng phép tính với nhóm giáo dục (bỏ tháng 9, 10 nếu có tăng học phí thì ghi rõ).
- Q2: thêm giá gạo của ba tháng sau vào hồi quy; tổng ba hệ số đó phải gần không.
- Q5: thêm giá nhiên liệu quý sau.
- Q6: số dư chi phí quý sau, khi đã có quý này, không được báo trước giá bán quý này.
- Q7: thực phẩm của hai tháng sau.

## 5. Thế nào là sai

- Bão không làm giá tăng nếu hiệu số gộp tháng 0 hoặc tháng 0–1 không vượt khoảng 90% của các tháng không bão, hoặc phép thử giả cũng lớn như vậy.
- Gạo thế giới không kéo lương thực nếu tổng hệ số 0–6 có khoảng 90% chứa không.
- Nhiên liệu không đẩy chi phí nếu hệ số Q5 có khoảng 90% chứa không.
- "Tăng dễ, giảm khó" sai nếu tổng hệ số phần giảm bằng hoặc lớn hơn phần tăng.
- Cách chính chứa không hoặc phép thử giả hỏng thì thẻ để mức độ là trống.

## 6. Giới hạn biết trước

Năm đợt bão chung một ít tỉnh nên không độc lập. Điều tra chi phí chỉ hỏi doanh nghiệp công nghiệp chế biến, không hỏi hộ kinh doanh. Hồi quy chỉ thấy đi cùng nhau. Không có số nào đo thẳng lương tối thiểu đi vào giá bán.
