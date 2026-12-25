# Cách đo, ghi trước khi tính (nhóm tăng trưởng và bán lẻ, 25/12/2026)

Thẻ 28 `vn-gdp` và thẻ 29 `vn-ban-le`. Viết xong và lấy SHA-256 trước phép ước lượng đầu tiên. Làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước

- Đã đọc lời văn các báo cáo quý 2020–2026 của Cục Thống kê: tăng trưởng, vốn ngân sách, bán lẻ. Đã biết năm 2023 vốn ngân sách tăng 21,2% mà GDP tăng 5%, năm 2024 vốn tăng 3,3% mà GDP tăng 7,1%. Đã biết chín tháng 2026 nhập khẩu tăng nhanh hơn xuất khẩu.
- Đã thấy bảng 21 tỉnh về vốn ngân sách và bảng tăng trưởng 34 tỉnh chín tháng 2026, chưa ghép hai bảng.
- Đã đọc thẻ 9, thẻ 13. Đã thấy tên các dòng trong sách "Kinh tế - xã hội 63 tỉnh" 2020–2024 và số của Hà Nội. Chưa ghép, chưa hồi quy số của 63 tỉnh.
- Chưa tính gì về thuế giá trị gia tăng quanh các mốc 2/2022, 1/2023, 7/2023.

## 1. Thẻ 28

**A. Đầu tư công kéo tăng trưởng?** Số liệu 63 tỉnh, 2020–2024.
- Cách chính A1: tăng trưởng GRDP thực (%) = b × [vốn khu vực Nhà nước năm nay trừ năm trước, chia GRDP giá hiện hành năm trước, %] + tỉnh + năm. Sai số gộp theo tỉnh. Khoảng 95%.
- Biến thể: A2 không có cột tỉnh; A3 bỏ năm 2021; A4 bỏ 2021 và 2022; A5 thêm vốn ngoài Nhà nước và vốn nước ngoài; A6 thêm độ trễ một năm; A7 bỏ 5% giá trị ngoài cùng của x.
- Phép thử phải ra số không: Z1 vốn của năm SAU đi với tăng trưởng năm nay; Z2 vốn Nhà nước với tăng trưởng nông nghiệp cùng năm.
- Kiểm riêng A8: 9 tháng 2026, các tỉnh có số: tăng trưởng GRDP theo mức tăng vốn ngân sách, có trừ tăng trưởng năm 2025 nếu ghép được.
- Lưu ý: xây dựng nằm trong GRDP, nên một phần dương là do cách cộng sổ, không phải lan tỏa.

**B. Xuất khẩu kéo tăng trưởng?**
- B1 cộng sổ: tỷ trọng năm 2025 × mức tăng 9 tháng 2026 cho tiêu dùng, tích lũy, xuất khẩu, nhập khẩu. Chỉ là phép cộng.
- B2 năm 1996–2025, Ngân hàng Thế giới: đổi của tăng trưởng GDP theo đổi của tăng trưởng xuất khẩu thực. Biến thể: bỏ 2020–2022; từ 2010.
- B3 bảng 63 tỉnh: tăng trưởng GRDP theo [xuất khẩu USD năm nay trừ năm trước, quy ra đồng, chia GRDP], có tỉnh và năm.
- Phép thử số không: xuất khẩu năm sau với tăng trưởng năm nay.

**C. Vì sao người dân không thấy khá lên?** Đặt cạnh nhau: GDP thực, GDP thực trên đầu người, thu nhập thực của người lao động, tổng thu nhập quốc gia so với GDP, phần của khu vực nước ngoài. Chỉ mô tả.

## 2. Thẻ 29

**D. Giá và lượng.** Từ mức tăng có giá và đã trừ giá mà Cục Thống kê in cho từng năm, từng quý cộng dồn. Phần do giá = ln(1+danh nghĩa) − ln(1+thực), chia cho ln(1+danh nghĩa).

**E. Thu nhập thực kéo bán lẻ?**
- E1 chính: 63 tỉnh, 2021–2024: % đổi tổng mức bán lẻ (hàng hóa, và riêng ăn uống lưu trú) theo % đổi thu nhập bình quân đầu người, trừ giá của tỉnh, có tỉnh và năm. Biến thể: bỏ 2021; không có cột tỉnh; thay bằng so hai đầu 2022–2024.
- E2 cả nước 1996–2025: tiêu dùng hộ gia đình thực trên đầu người theo tổng thu nhập quốc gia thực trên đầu người, đổi của mức tăng.
- Phép thử số không: thu nhập năm sau với bán lẻ năm nay.

**F. Khách quốc tế.** Mức trần: phần tăng thu từ khách quốc tế quy ra đồng chia phần tăng tổng mức bán lẻ, 9 tháng 2026. Mức giữa: chỉ tính các khoản khách chi nằm trong tổng mức bán lẻ, theo điều tra chi tiêu khách.

**G. Thuế giá trị gia tăng.** Bán lẻ hàng hóa theo tháng, đã trừ CPI. Ba lần đổi: 1/2/2022 giảm, 1/1/2023 tăng lại, 1/7/2023 giảm. Đo: trung bình 3 tháng sau trừ 3 tháng trước, trừ đi cùng cửa sổ ở các năm thuế không đổi. Thêm cửa sổ 1 tháng để xem mua trước. Lần 2/2022 dính Tết và dịch nên chỉ kể, không tính. Phép thử số không: cùng phép đo ở năm không đổi thuế; nếu độ lệch giữa các năm này lớn hơn 1 điểm % thì phép đo không đủ sắc.

## 3. Thế nào là sai

- Đầu tư công: khoảng 95% của A1 chứa 0, hoặc Z1 hay Z2 khác 0 rõ, thì hướng tối đa "thấp".
- Xuất khẩu: B2 và B3 ngược dấu nhau thì hướng tối đa "thấp".
- Thu nhập: E1 chứa 0 thì tối đa "thấp".
- Thuế: hai lần đổi năm 2023 không cùng ra đúng hướng thì tối đa "rất thấp".
- Có khoảng chứa 0 thì không ghi mức độ.
