# Làm khác so với `phuong-phap.md`

1. **25/12/2026, trước khi chạy phép tính đầu tiên.** Chuỗi % tháng của chỉ số nhiên liệu thiếu quá nhiều tháng (Cục Thống kê không nêu đều), nên không ghép được bình quân quý. Q5 dùng giá bán lẻ thật: trung bình của xăng E5 và dầu diesel, bình quân theo ngày trong quý (`du-lieu/gia_ban_le_xang_dau.csv`). Q7 dùng nhóm giao thông của CPI thay cho nhiên liệu, vì nhóm này phần lớn là xăng dầu và có đủ tháng.
2. **25/12/2026, sau khi thấy kết quả.** Thêm phép tính Q1 chỉ với hai đợt chưa nhìn trước (10/2022, 10/2025), mã `p19_bao_mu_*`. Kết quả yếu hơn hẳn số gộp, và thẻ nói ra.
3. Đợt 10/2025: `phuong-phap.md` ghi "bão số 10, 11"; Cục Thống kê ghi bão số 11 và 12. Tháng và nhóm tỉnh không đổi.
4. Q8 thêm so sánh giá ăn uống ngoài tháng 7–8 năm 2022 và 2024 với các năm khác (`p18_anngoai_t7_*`). Năm 2022 trùng đợt xăng dầu tăng, nên thẻ không dùng.
5. Quan hệ "chi phí chuyển sang giá bán" và "lãi vay" ở thẻ 18 đặt sau khi đã xem số liệu. Lãi vay không có phép đo nào.

## Sau khi có người soát (25/12/2026)

- Thẻ 18: bỏ "chuyển sang giá bán" khỏi danh sách nguyên nhân, vì nó xảy ra sau chi phí. Xăng dầu hạ còn thấp / rất thấp, vì số đo là của doanh nghiệp chế biến, không phải hộ nhỏ.
- Thẻ 19: bão, thêm hai đợt nhẹ hơn (`S_bao_bay_dot_*`), khoảng mở rộng thành 0,7–1,9. Gạo hạ còn thấp, vì bỏ hai đợt giá sốt thì không còn rõ (`S_gao_2012_6_2023`).
