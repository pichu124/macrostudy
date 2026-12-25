# Cách đo thẻ 9 (xuất khẩu sang Mỹ), ghi trước khi tính

Viết ngày 25/12/2026, lấy mã SHA-256 trước phép ước lượng đầu tiên. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước

- Số tổng: 11 tháng 2026 Việt Nam ghi 179,03 tỷ USD sang Mỹ; năm 2025 Mỹ ghi 193,9 tỷ USD nhập từ Việt Nam, +42,2%; xuất siêu sang Mỹ 11 tháng 2026 +29,5%.
- Tên cột, tên dòng và số ô có số trong bảng của Cục Thống kê. CHƯA nhìn một giá trị nào theo mặt hàng và thị trường.
- Danh sách hàng miễn thuế Mục 301 (phụ lục I, văn bản USTR 23/7/2026): có máy tính 8471, 8473.30, điện thoại thông minh 8517.13, thiết bị mạng 8517.62, ổ nhớ 8523.51, màn hình 8524 và 8528.52, chíp 8541, 8542; cà phê, chè, hồ tiêu, hạt điều, cao su thô.
- Tôi biết trước, từ tin chung, rằng xuất khẩu điện tử tăng mạnh. Hướng của nhóm máy tính vì vậy không phải phép thử mù. Kết quả của hàng chịu thuế so với cùng hàng đó sang nước khác thì mù thật.

## Dữ liệu

Cục Thống kê, "Số liệu xuất nhập khẩu các tháng", bảng V03 (theo nước), V04 (nước x mặt hàng), V05 (nhập khẩu, nước x mặt hàng), 2018, 2020–9/2026, nghìn USD, số sơ bộ, nơi xuất ghi. Phía Mỹ: IMF DOT qua DBnomics (tới 5/2025), trang USTR. Nhu cầu hàng hóa và đầu tư máy tính của Mỹ: BEA qua DBnomics.

## Nhóm hàng (chốt trước)

- **Chịu thuế (C):** xơ sợi; vải mành; túi xách; thủy tinh; sản phẩm chất dẻo; mây tre cói; gốm sứ; nội thất không phải gỗ; nguyên phụ liệu dệt may; máy ảnh; hải sản; dệt may; giấy; giày dép; gỗ; đồ chơi, thể thao; bánh kẹo; gạo.
- **Miễn (M):** máy vi tính và linh kiện (M1, có dính AI); điện thoại và linh kiện (M2, gần như không dính AI).
- **Nông sản miễn từ 13/11/2025 (N):** cà phê, chè, hồ tiêu, hạt điều.
- **Để ngoài:** hàng thuế Mục 232 (sắt thép, sản phẩm sắt thép, kim loại khác, xe và phụ tùng, dây điện, sản phẩm cao su); hàng lẫn (máy móc thiết bị khác, hóa chất, rau quả); đá quý; dầu thô; cao su; thức ăn gia súc. Máy móc thiết bị khác báo riêng.
- Chỉ giữ mặt hàng bình quân từ 1 triệu USD/tháng sang Mỹ năm 2024.
- **Nước so sánh (K):** EU + Nhật Bản + Hàn Quốc + Ô-xtrây-li-a, cộng lại.

## Phép đo

Mỗi giai đoạn so với **đúng các tháng đó của năm 2024**, lấy ln. Giai đoạn: P1 = 4–7/2025 (thuế 10%, chờ mức mới); P2 = 8–12/2025 (20%); P3 = 3–7/2026 (phụ thu tạm thời); P4 = 8–9/2026 (12,5%). Chính: **P = 8/2025–9/2026** gộp.

1. **T1 (chính).** D(nhóm) = [Δln sang Mỹ] − [Δln sang K]. Báo D(C), và D(M) để so. Khoảng không chắc: bốc lại mặt hàng 2.000 lần, khoảng 95%. Báo cả trung bình không trọng số và trung vị giữa các mặt hàng.
2. **T2.** D(C) − D(M2): cùng thời gian, cùng nước, khác ở chỗ được miễn thuế.
3. **T3 (AI).** D(M1) − D(M2): cùng được miễn, khác ở chỗ dính AI. Kèm: đổi 4 quý của xuất khẩu máy tính sang Mỹ theo đổi 4 quý của đầu tư máy tính ở Mỹ (BEA), sai số Newey–West 4.
4. **T4 (nhu cầu).** Đổi 4 quý (ln) của nhập khẩu Mỹ từ Việt Nam (IMF, 2002Q1–2025Q1) theo đổi 4 quý của tiêu dùng hàng hóa thật ở Mỹ; Newey–West 4. Kiểm: chỉ tới 2019; bỏ 2008–2009; thêm tổng nhập khẩu Mỹ.
5. **T5 (chia phần).** Mức tăng xuất khẩu sang Mỹ 9 tháng 2026 so 9 tháng 2024: mỗi nhóm góp bao nhiêu phần trăm.
6. **T6 (mua trước).** ln xuất khẩu C sang Mỹ trừ sang K: P1 so với P2.
7. **T7 (hàng Trung Quốc).** Nhập máy tính, linh kiện từ Trung Quốc so với xuất sang Mỹ. Chỉ mô tả.

## Phải ra số không

- **G1:** ngày giả. 8/2023–9/2024 so cùng tháng năm 2022 cho nhóm C, D phải gần 0 (khoảng 95% chứa 0).
- **G2:** nước giả. Coi EU là "Mỹ", so với Nhật + Hàn + Ô-xtrây-li-a trong P: phải gần 0.
- **G3:** nhu cầu Mỹ của năm sau không được giải thích xuất khẩu năm nay.

## Thế nào là sai

- Thuế (−): không được ủng hộ nếu D(C) ≥ 0 hoặc khoảng 95% chứa 0. Nếu G1 hoặc G2 hỏng thì không được lên bậc.
- Nhu cầu (+): sai nếu hệ số ≤ 0.
- AI (+): sai nếu D(M1) ≤ D(M2), hoặc hệ số theo đầu tư máy tính ≤ 0.

Nhắc: D đo tác động **gộp**, gồm cả đơn hàng chuyển từ Trung Quốc sang, không phải "thuế tăng 1% thì xuất khẩu giảm mấy %".
