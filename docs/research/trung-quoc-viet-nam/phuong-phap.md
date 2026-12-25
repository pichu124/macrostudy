# Cách đo, ghi trước khi tính (thẻ 24 `cny`, thẻ 25 `vn-nhap-tu-trung-quoc`), 25/12/2026

Viết xong và lấy SHA-256 trước phép ước lượng đầu tiên của nhóm này. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Nhóm `ty-gia-usd-vnd` đã đo: USD thế giới (rổ rộng, có cả nhân dân tệ) +1% đi cùng USD/CNY +0,83% (2016–2026), USD/VND +0,2%. Vì vậy hướng của câu A không còn là phép thử mù.
- Năm 2025, 2026 nhân dân tệ lên giá; tiền đồng 2025 mất giá, 2026 lên giá. Lãi suất Mỹ cao hơn Trung Quốc mà tệ vẫn lên trong 2026.
- Đã xem bảng tổng theo năm của Cục Thống kê về nhập từ Trung Quốc theo mặt hàng (2018, 2020–9/2026), nên phần kể tỷ trọng không mù. Đã thấy thép Trung Quốc cả năm 2025 ít hơn 2024. Chưa chạy hồi quy nào về nhập khẩu, chưa xem lượng (tấn) hay giá bình quân.

## Dữ liệu
Tỷ giá: Fed H.10, bình quân tháng và từng ngày. USD/VND: chuỗi của nhóm `ty-gia-usd-vnd`. Lãi suất 3 tháng và 10 năm của Mỹ, Trung Quốc: OECD qua DBnomics (tới 4/2026). Nhập, xuất theo nước và mặt hàng: Cục Thống kê, biểu V04, V05 (2018, 2020–9/2026). Chuỗi dài: IMF DOT và IFS qua DBnomics. Số của Finhay chỉ để xem, không vào phép tính chấm bậc.

## Thẻ 24
**A. USD thế giới → USD/CNY.** Đo USD bằng rổ các nước giàu (không có tệ trong rổ). Cách chính A1: %Δ tháng USD/CNY theo %Δ USD tháng này và 3 tháng trước, cộng hệ số, 1/2016–11/2026, Newey–West 6. Cách kiểm: A2 thay đổi 12 tháng; A3 chống số lạ (Huber); A4 riêng 2016–2021 và 2022–2026; A5 rổ rộng. Phải ra số không: USD của 1–3 tháng sau.
Ghi mức độ nếu A1 có khoảng 95% trên 0 và cả hai giai đoạn dương. Khoảng là nhỏ nhất tới lớn nhất của A1–A5. Sai nếu A1 ≤ 0 hoặc một giai đoạn âm.
**B. Lãi suất Mỹ trừ Trung Quốc → USD/CNY.** B1: thay đổi chênh lệch 3 tháng (tháng này và 3 tháng trước, cộng lại), trừ phần của USD nước giàu, 2016–4/2026. B2: như vậy với lãi suất 10 năm. B3: mức chênh lệch hôm nay đoán USD/CNY 3 tháng sau. Phải ra số không: cùng phép B1 cho baht Thái. Sai nếu B1 và B2 đều âm. Ghi mức độ chỉ khi B1 và B2 cùng có khoảng 95% trên 0.
**C. Điều hành của Ngân hàng Nhân dân Trung Quốc.** C1, từng sự kiện: ngày đổi cách đặt mốc 11/8/2015 và mọi lần đổi tỷ lệ dự trữ bắt buộc với tiền gửi ngoại tệ từ 2021 (tăng = kéo tệ yếu đi, giảm = đỡ tệ). Đo %Δ USD/CNY từ phiên trước tới phiên sau ngày báo, trừ trung bình baht, ringgit, đô la Singapore, won, đô la Đài Loan, rupee cùng lúc. So với độ lệch chuẩn hai phiên của 60 phiên trước. Đúng nếu ít nhất 5/6 lần đi đúng hướng. C2: độ rung của tệ so với các đồng châu Á. Không có số tỷ giá tham chiếu dạng chuỗi nên không đo được mốc tham chiếu.
**D. Tệ yếu thì đồng có yếu theo?** D1: %Δ USD/VND theo %Δ USD/CNY tháng này và tháng trước, trừ USD nước giàu (hai tháng). D2: như D1, trừ thêm trung bình sáu đồng châu Á kia. D3: D2 riêng 2016–2021, 2022–2026. D4: tháng tệ yếu từ 1,5% trở lên, đồng đi thế nào so với tháng khác. Phải ra số không: tệ của 1–2 tháng sau. So thêm: thay tệ bằng từng đồng châu Á khác.
Chỉ nối `cny` tới `usd-vnd` nếu D2 có khoảng 95% trên 0 và hai giai đoạn cùng dương.

## Thẻ 25
**E. Xuất khẩu → nhập từ Trung Quốc.** E1: theo quý, % so cùng quý năm trước, nhập từ Trung Quốc theo tổng xuất khẩu của Việt Nam trừ phần bán sang Trung Quốc, quý 1/2011–quý 3/2026, Newey–West 4. E2: như E1, trừ thêm nhịp tăng xuất khẩu của Trung Quốc sang nơi khác (tới 2025). E3: theo ngành từ 2021: điện tử với điện tử + điện thoại; vải, sợi, phụ liệu với dệt may + giày. Phải yếu hơn: ghép chéo ngành. E4: chia đôi giai đoạn. Ghi mức độ nếu E1 và E2 có khoảng 95% trên 0 và hai nửa cùng dương.
**F. Hàng Trung Quốc rẻ đi so với nơi khác → nhập nhiều hơn.** Bảy mặt hàng có số tấn: sợi, sắt thép, kim loại thường, giấy, chất dẻo, cao su, phân bón. Giá bình quân = trị giá / tấn. F1 (chính): theo quý, thay đổi một năm của log(lượng Trung Quốc / lượng các nước khác trong biểu) theo thay đổi một năm của log(giá Trung Quốc / giá nơi khác) **quý trước**, có hằng số riêng từng mặt hàng, sai số gộp theo quý. F2: cùng quý, biết trước là lệch về phía âm vì giá tính bằng cách chia cho lượng. F3: tổng nhập từ Trung Quốc trừ tổng nhập nơi khác theo chỉ số giá xuất khẩu Trung Quốc (IMF, tới 2024) quý trước. Đúng hướng là âm. Phải ra số không: giá quý sau. Sai nếu F1 ≥ 0.
**G. Thuế chống bán phá giá.** Thép: log(tấn từ Trung Quốc / tấn nơi khác), 12 tháng trước thuế tạm 3/2025 so với 8/2025–9/2026, trừ mức đổi trung bình của giấy, chất dẻo, sợi, kim loại thường. Phải ra số không: cùng phép dời về trước một năm. Sai nếu ≥ 0.
**H. Kể chuyện bằng tỷ trọng.** Nhóm "linh kiện, nguyên liệu, máy", "tiêu dùng rõ ràng", "lẫn lộn" theo tên mặt hàng của Cục Thống kê. Phần đi Mỹ: nhân hàng đầu vào của một ngành với tỷ lệ ngành đó bán sang Mỹ; đây là ước theo tỷ lệ, không phải số đo.

Mọi cấu hình đã chạy đều ghi vào `ket-qua.json`.
