# Cách đo, ghi trước khi tính (25/12/2026)

Thẻ 22 `us-tieu-dung`, thẻ 23 `us-nha-o`. Sau khi lấy mã SHA-256 thì không sửa; làm khác ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Số cuối của từng chuỗi khi tải (tỷ lệ tiết kiệm tháng 10/2026, lợi suất 10 năm tháng 11/2026, trị giá gỗ Việt Nam sang Mỹ theo năm 2018–2026).
- Kết quả của người khác: lượng mua giảm 0,57% khi mức chịu thuế tăng 1 điểm (Fed, 2026); khóa lãi vay giải thích 44% mức giảm dời nhà 2021–2022 (Fed); người được thưởng một tháng lương nói sẽ tiêu 22%; Fed nói nhà ở yếu, tiêu dùng năm 2026 chậm lại vì thu nhập thật chậm.
- Nhóm `xuat-khau-my` đã thấy: tiêu dùng hàng hóa Mỹ và hàng nhập từ Việt Nam đi cùng nhau gần như nhờ 2008–2010 và 2020–2021.
- Chưa chạy hồi quy nào dưới đây.

## Dữ liệu
BEA và Fed qua DBnomics (`du-lieu/my.csv`), xuất khẩu của Cục Thống kê (`du-lieu/vn_xuat_khau.csv`). Mức đổi = 100 × chênh log. Sai số Newey–West, 4 trễ. Thiếu số 2019 của xuất khẩu Việt Nam.

## Thẻ 22
**Q1. Thu nhập thật trừ trợ cấp tăng 1% thì tiêu dùng thật tăng mấy % sau một năm?**
- A1 (chính): mức đổi theo quý của tiêu dùng thật trên mức đổi thu nhập cùng quý và 3 quý trước, 1985Q1–2019Q4, cộng bốn hệ số.
- A2: như A1, 2010Q1–2026Q3, bỏ 2020Q1–2021Q4. A3: như A1, chỉ dùng 4 quý trước (không dùng cùng quý). A4: đổi so cùng quý năm trước, 1985–2019.
- Tách hàng bền, đồ nội thất, quần áo giày dép, dịch vụ: như A1.
- Phải ra gần 0: chi cho y tế (do bảo hiểm trả là chính).
- Đây là hai số cùng lên xuống: tiêu dùng cũng tạo ra thu nhập. Không coi là đã tách nguyên nhân.
- Sai nếu A1 bằng 0 hoặc âm, hay sai số 95% chứa 0.

**Q2. Thuế quan 2025: nhóm hàng nhập nhiều có đắt lên và bán chậm đi so với nhóm ít nhập?**
- B1: bốn nhóm nhập nhiều (đồ nội thất gia dụng, đồ giải trí, quần áo giày dép, hàng bền khác) so với sáu nhóm ít chạm thuế (ăn uống lưu trú, dịch vụ giải trí, dịch vụ khác, y tế, nhà ở, tài chính). Mức đổi mỗi năm từ 1/2025 tới 10/2026 trừ mức đổi mỗi năm từ 1/2023 tới 1/2025; lấy trung bình nhóm, hiệu hai nhóm. Giá và lượng riêng.
- Phép thử giả: cùng phép tính lùi về 1/2017 so với 1/2015–1/2017, đích 1/2018 (trước thuế 2018).
- Chỉ mười nhóm: dùng làm dấu hiệu, không làm mức độ.
- Sai nếu giá nhóm nhập nhiều không tăng nhanh hơn.

**Q3. Khi người Mỹ bớt mua, món nào giảm trước?** Đổi từ 2007Q4 tới 2009Q2, và 2021Q4–2023Q4, của từng nhóm. Kể thẳng.
**Q4. Nối tới Việt Nam:** mức đổi so cùng quý năm trước của xuất khẩu dệt may, giày, gỗ sang Mỹ với tiêu dùng nhóm tương ứng ở Mỹ, 2021Q1–2026Q3; so với hàng sang Nhật (phải yếu hơn).

## Thẻ 23
**Q5. Lãi suất dài hạn tăng 1 điểm thì xây nhà riêng lẻ đổi mấy % sau hai năm?**
- N1 (chính): mức đổi theo quý của lượng xây nhà riêng lẻ trên mức đổi lợi suất 10 năm của 1–8 quý trước, có thêm 4 quý trước của mức đổi tiêu dùng thật để trừ bớt nhịp kinh tế, 1985Q1–2019Q4; cộng tám hệ số.
- N2: thay bằng lãi vay mua nhà 30 năm, 1985Q1–2016Q3. N3: N1 tới 2026Q3, bỏ 2020Q1–2021Q4. N4: N1 không có tiêu dùng. N5: N1 bỏ 2006Q1–2010Q4.
- Phải ra gần 0: chi y tế. Phép thử ngược chiều thời gian: lợi suất 1–4 quý SAU không được giải thích xây nhà.
- Từng đợt lợi suất 10 năm tăng: 1994, 1999, 2013, 2018, 2022, 2026: kể mức đổi của lãi và của xây nhà bốn quý sau.
- Sai nếu N1 bằng 0 hoặc dương, hay sai số chứa 0.

**Q6. Khóa lãi vay.** Tính lãi bình quân của khoản vay đang có = tiền lãi cả năm / dư nợ bình quân năm. So với lợi suất 10 năm cộng 1,7 điểm (chênh bình quân tới 2016 sẽ tính lại từ số). Chỉ mô tả; mức độ lấy từ nghiên cứu có so nhóm.

**Q7. Đồ gỗ Việt Nam.** Mức đổi so cùng quý của gỗ sang Mỹ với xây nhà riêng lẻ và với tiêu dùng đồ nội thất ở Mỹ, 2021Q1–2026Q3; so với gỗ sang Nhật.

## Mức độ
Sai số cách chính chứa 0 thì để trống mức độ. Mẫu dưới 30 thì không ghi mức độ.
