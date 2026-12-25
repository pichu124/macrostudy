# Ghi thêm, 25/12/2026, sau khi tính

`phuong-phap.md` giữ nguyên từ trước phép tính đầu tiên. Các chỗ khác kế hoạch:

**Thẻ 28**
- B3 (xuất khẩu theo 63 tỉnh) không làm được: sách 63 tỉnh chỉ in xuất khẩu cho 7 tỉnh. Vì vậy phép so dấu B2 với B3 cũng không có. Hướng vẫn giữ ở mức thấp.
- A8 chỉ có 21 tỉnh, là các tỉnh được Cục Thống kê in vì vốn lớn, không phải chọn ngẫu nhiên. Trừ tăng trưởng năm 2024 của tỉnh chứ không phải năm 2025 (cột 2025 của 34 tỉnh chưa ghép được). Mẫu số là GRDP 2024 cộng từ các tỉnh cũ theo danh sách sáp nhập.
- A8b, có trừ tăng trưởng cũ, ra 0,37 với khoảng 0,01 tới 0,72, vừa đủ khác 0. Không đưa vào thân bài vì chỉ 21 tỉnh và A8 chứa 0.
- B1 cộng bốn phần ra 6,7 điểm, thấp hơn 9,01%: tỷ trọng theo giá hiện hành còn mức tăng theo giá 2020, và thiếu phần sai số thống kê. Vì vậy thẻ không in −4,1 điểm, chỉ dùng tỷ lệ nhập trên xuất.
- B2 chạy từ 1991 thay vì 1996, vì chuỗi Ngân hàng Thế giới có từ sớm hơn.
- Phép thử B2z (xuất khẩu năm sau) ra −0,09, khoảng −0,19 tới 0,00: sát mép khác 0. Lại một lý do để hướng dừng ở thấp.
- Thêm ngoài kế hoạch: `28_A9_tu_nhan`, `28_dtc_tran_*`, `28_ty_le_nk_xk`, `28_nguong_nk_xk`, `28_C_luong_thuc`, `28_C_ksms_thuc`.

**Thẻ 29**
- E1 bỏ các dòng đổi trên 50% hoặc CPI ngoài 98–108 (Hưng Yên, Ninh Bình, Hòa Bình, Long An, Hà Giang, Bình Dương), vì sách in lệch hẳn. Ngưỡng này đặt sau khi thấy dòng lỗi, trước khi hồi quy. Giữ cả ra 0,57 (`29_E1_du`), không đổi kết luận.
- G: Cục Thống kê sửa gốc số bán lẻ đầu mỗi năm, nên so tháng 12 với tháng 1 bằng số in thô bị gãy. Cách "đưa về cùng gốc" (lấy số năm sau chia mức tăng cùng kỳ) nghĩ ra sau khi thấy chỗ gãy, trước khi xem kết quả cuối. Số thô vẫn báo, đuôi `_tho`; dùng số thô thì hàng hóa quanh 1/1/2023 ra +2,8% thay vì −0,3%.
- G mốc tháng 1 chỉ còn hai năm so sánh (2024, 2025), vì năm 2026 cần số tháng 12/2026 chưa có.
- Chưa rõ doanh thu bán lẻ của Cục Thống kê có gồm thuế giá trị gia tăng hay không. Nếu không gồm, trừ giá bằng CPI sẽ làm lệch phép đo tới gần 2%.
- CPI đổi gốc từ tháng 11/2025; nối bằng mức tăng cùng kỳ tháng 12.
- F: 26.000 và 26.500 đồng một USD là số tròn để quy đổi. Tỷ lệ khoản đi lại lấy từ Niên giám thống kê 2025, bảng 275, số năm 2024 (210,4 trên 1.164,8 USD mỗi lượt).

**Nguồn bị mạng chặn, không lách:** vov.vn, tuoitre.vn, vietnamnet.vn, vneconomy.vn, vietnamplus.vn, baodauthau.vn, lsvn.vn, oecd.org, adb.org, worldbank.org (trừ kho số liệu api), nber.org, bfi.uchicago.edu, restud.com, cepr.org, usitc.gov, mof.go.jp.

## Sau khi có người soát (25/12/2026)

- Thẻ 28: hạ hướng cả hai quan hệ xuống "rất thấp". Phép để vốn hai năm cùng lúc thấy vốn năm sau đi cùng tăng trưởng năm nay. So thu nhập với GDP trên mỗi người có việc, không phải trên mỗi người dân.
- Thẻ 29: bỏ khoảng mức độ của khách quốc tế, vì đó chỉ là hai cách chia sổ của một kỳ. Đưa ba chỗ yếu của phép đo thuế vào thẻ.
- Nghiên cứu cấp tỉnh khác nói đầu tư công có tác động dương: chưa mở được, chưa xác nhận.
