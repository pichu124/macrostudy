# Phương pháp, viết trước khi ước lượng (25/12/2026)

## Đã thấy gì trước (nên không phải phép thử mù)
- Khách theo nước năm 2015, 2016 (lũy kế): nhóm được miễn thị thực từ 1/7/2015 không tăng rõ hơn Hà Lan. Khách 11 tháng và tháng 11/2026 theo nước: Nga tăng vọt, Hàn Quốc giảm, Ba Lan, Séc tăng nhanh hơn Bỉ, Hà Lan. Tỷ lệ tháng 11/2025.
- Dệt may, giày: thẻ `vn-xuat-khau-my` đã cho biết hàng sang Mỹ sau 8/2025 vẫn tăng nhanh hơn nơi khác, và năm 2023 giảm mạnh dù người Mỹ mua thêm. Tổng 11 tháng 2026 và chỉ số lao động tháng 11/2026.
- Chưa chạy phép ước lượng nào dưới đây.

## Thẻ 38: khách quốc tế
**A. Đợt miễn thị thực 1/7/2015** (Anh, Pháp, Đức, Tây Ban Nha, Ý). So: Bỉ, Hà Lan, Thụy Sĩ, Mỹ, Canada, Úc, Niu Di-lân (chưa được miễn). Số chính: mức tăng log 2014→2016 của nhóm được miễn trừ nhóm so sánh. Khoảng: đổi nhãn mọi cách chọn 5 trong 12 nước. Phép thử phải ra số không: cùng hiệu số cho 2010→2014 (tính theo hai năm); nhóm giả Đan Mạch, Na Uy, Thụy Điển (đã được miễn từ trước). Phụ: 2014→2018.
**B. Đợt 15/8/2025** (Hà Lan, Bỉ, Thụy Sĩ, Ba Lan; Séc thiếu số cũ). So chính: Tây và Bắc Âu đã được miễn sẵn (Anh, Pháp, Đức, Ý, Tây Ban Nha, Thụy Điển, Đan Mạch, Na Uy). So phụ: Mỹ, Canada, Úc, Niu Di-lân. Số chính: tăng log 9/2025–8/2026 so với 9/2024–8/2025, nhóm được miễn trừ nhóm so. Khoảng: đổi nhãn. Phép thử: ngày giả một năm trước. Mốc giả còn dính hồi phục sau dịch và (Ba Lan, Thụy Sĩ) đợt miễn theo tour 3/2025.
**C. Kinh tế nước gửi và tỷ giá.** Bảng nước × năm 2015–2019, tăng log khách theo tăng GDP thật nước gửi và thay đổi tỷ giá thật (đồng tiền nước gửi so với VND, đã trừ giá cả), có hiệu ứng năm; sai số gom theo nước. Phép thử: GDP và tỷ giá của năm SAU không được giải thích năm nay. Kiểm phụ: bỏ Trung Quốc, Hàn, Nga; giai đoạn 2024–2025.
**D. Lượt không phải tiền.** Giữ mức chi mỗi lượt năm 2024 theo từng nước, tính tiền tăng bao nhiêu khi cơ cấu khách đổi, so với lượt tăng bao nhiêu. Chỉ là phép cộng, không phải đo nhân quả.
Đường bay: chỉ có trường hợp Nga, một đợt, không có số chuyến bay theo nước nên không ước lượng.
**Thế nào là sai:** hiệu số A và B đều âm hoặc phép thử giả lớn bằng phép chính thì "thị thực" không được quá bậc thấp. Khoảng chứa 0 thì không ghi mức độ.

## Thẻ 39: dệt may, giày
**E. Sức mua.** Theo quý, 2021–Q3/2026: thay đổi log so cùng quý năm trước của dệt may và giày Việt Nam sang Mỹ theo chi tiêu thật quần áo giày dép của người Mỹ. Sang EU theo lượng bán lẻ EU (nguồn dừng 2/2025). Sai số Newey–West 4 quý. Phép thử phải ra số không: chi tiêu y tế Mỹ; chi tiêu quần áo Mỹ một năm SAU; hàng sang Nhật + Hàn theo chi tiêu Mỹ. Kiểm phụ: bỏ 2021; trễ 1–2 quý.
**F. Thuế Mỹ.** Dệt may, giày: tăng log 9/2025–8/2026 so với 9/2023–8/2024 sang Mỹ trừ sang nơi khác (EU, Nhật, Hàn, Úc), theo tháng cùng kỳ. Ngày giả: cùng cách cho 9/2023–8/2024 so với 9/2021–8/2022. Một đợt, hai mặt hàng, nên không tính là đo được dù ra số nào.
**G. Nguyên liệu.** Tỷ trọng Trung Quốc trong vải, sợi, phụ liệu nhập, 2018, 2020–9 tháng 2026. Mô tả.
**H. Đơn hàng → việc làm.** Theo tháng: chỉ số lao động so cùng kỳ của ngành may, ngành da theo tăng xuất khẩu (gộp 3 tháng) dệt may, giày. Phép thử: xuất khẩu một năm sau; lao động ngành điện tử theo xuất khẩu dệt may.
**Thế nào là sai:** y tế hay chi tiêu năm sau "giải thích" mạnh bằng quần áo cùng quý thì phép đo hỏng, chấm rất thấp.

Mọi cấu hình đều báo trong `tinh/ket-qua.json`. Số nghĩ ra sau khi xem kết quả mang mã bắt đầu bằng `X_`.
