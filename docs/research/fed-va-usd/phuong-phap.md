# Cách đo, thẻ 4 (us-lai-suat-fed) và thẻ 5 (suc-manh-usd)

Viết ngày 25/12/2026, trước khi chạy phép ước lượng đầu tiên.

## Đã thấy gì trước khi viết

- Thông cáo Fed 16/9, 28/10, 9/12/2026; họp báo và dự báo 9/12/2026; biên bản 28/10/2026.
- Ghi chú của Fed năm 2017 (USD mạnh lên 3,41% tới 6,7% cho mỗi điểm lãi suất bất ngờ), ghi chú 2024 (3,5%), bài FEDS 2023-070, tóm tắt vài bài về hàm phản ứng của Fed.
- Chỉ mở vài dòng đầu và cuối của các chuỗi số để kiểm định dạng. Chưa vẽ, chưa hồi quy.
Vì vậy hướng dương của cả hai thẻ là điều đã đoán trước; phép thử có giá trị nằm ở phần "phải ra số không", ngoài mẫu và các giai đoạn nhỏ.

## Dữ liệu

- Quý, Mỹ: tệp HISTDATA của mô hình FRB/US, trang Fed, bản 10/2026, tới quý 2/2026: RFF (lãi suất Fed bình quân quý), PICX4 (lạm phát PCE lõi 4 quý), LUR (thất nghiệp), LURNAT (mức thất nghiệp bình thường do Fed ước). Đây là số đã sửa, không phải số Fed thấy lúc đó.
- Ngày: chỉ số USD rộng và chỉ số các nước giàu (H.10, đo giữa trưa New York), lợi suất 2 năm và 10 năm (H.15). Lợi suất 2 năm khu vực euro hạng AAA (ECB qua DBnomics).
- Tháng: lãi suất 3 tháng (OECD qua DBnomics); tỷ trọng rổ USD năm 2016 (Fed).
- Ngày họp Fed: trang lịch họp của Fed.
- BLS đã hết lượt tải trong ngày nên không dùng.

## Thẻ 4: Fed phản ứng ra sao

i = lãi suất Fed, π = PCE lõi 4 quý, u = thất nghiệp − mức bình thường.

- **A (chính):** i(t) = a + ρ i(t−1) + b π(t) + c u(t). Tác động khi Fed đã chỉnh xong: b/(1−ρ), c/(1−ρ). Sai số Newey–West 4 trễ, phương pháp delta.
- **B:** i(t) = a + β π(t) + γ u(t), không có quán tính. Newey–West 8 trễ.
- **C:** thay đổi 4 quý của i theo thay đổi 4 quý của π và u. Newey–West 8 trễ.
Mỗi cách chạy ba giai đoạn: 1987Q3–2008Q3; 2009Q1–2026Q2; cả hai. Bỏ các quý lãi suất chạm đáy (RFF dưới 0,25) ở giai đoạn sau và cả hai; với A và C bỏ cả khi quý so sánh chạm đáy. Báo thêm bản không bỏ.

**Khoảng mức độ ghi trong thẻ** là nhỏ nhất và lớn nhất của A, B, C ở giai đoạn 1987Q3–2008Q3 và cả hai giai đoạn (sáu số). Nếu khoảng này chứa số trái dấu thì để trống mức độ.

**Độ trễ:** số quý để đi được nửa đường, ln(0,5)/ln(ρ), ở hai giai đoạn đó.

**Phải ra số không:** thay π bằng chính nó dịch vòng đi k quý (k = 20 tới hết trừ 20) rồi chạy A và C, giai đoạn 1987Q3–2008Q3 và cả hai. Trung vị phải gần 0, và hệ số thật phải nằm ngoài 95% các số dịch vòng (hai phía). Làm như vậy với u.

**Ngoài mẫu:** mỗi quý từ 2000Q1, chỉ dùng số tới quý đó, đoán thay đổi lãi suất 4 quý tới từ i, π, u; so sai số với câu "giữ nguyên". Báo cả giai đoạn, trước 2009, 2009–2021, từ 2022. Lãi suất đoán không được dưới 0,125.

**Công thức kiểu Taylor đặt sẵn (không ước):** như Báo cáo chính sách tiền tệ của Fed: r + π + 0,5(π−2) + (u_bình_thường − u), và bản nặng việc làm: hệ số 2. r lấy 2 (Taylor 1993) và lấy từ dự báo dài hạn tháng 12/2026 (3,4 − 2). Tính ở 2009Q3, 2021Q4 và cuối 2026 (lạm phát lõi và thất nghiệp Q4 theo dự báo trung vị của Fed), so với lãi suất thật.

**Hướng bị coi là sai** nếu tác động dài hạn của lạm phát bằng 0 hoặc âm (của thất nghiệp: bằng 0 hoặc dương) ở từ hai trong ba cách, giai đoạn gộp; hoặc phép dịch vòng không phân biệt được ở cả A và C.

## Thẻ 5: chênh lệch lãi suất và USD

- **E (chính, tách nguyên nhân):** ngày Fed họp theo lịch, 2006–12/2026. y = 100·ln(USD trưa hôm sau / USD trưa ngày họp); x = lợi suất 2 năm cuối ngày họp − cuối ngày trước. Thông cáo ra sau buổi trưa. OLS, sai số vững. Biến thể: E2 bỏ 8/2008–6/2009 và năm 2020; E3 hồi quy Huber; E4 trừ đi thay đổi lợi suất 2 năm khu vực euro từ ngày họp tới hôm sau; E5 chỉ số các nước giàu. Giai đoạn: 2006–2014, 2015–2021, 2022–2026.
- **M (đi cùng):** thay đổi cuối tháng tới cuối tháng của USD rộng theo thay đổi chênh lệch lợi suất 2 năm Mỹ − euro, 2006–2026. M2: bình quân tháng. M3: chênh lệch lãi suất 3 tháng với rổ khu vực euro, Canada, Mexico, Trung Quốc, Nhật, Hàn, Anh, Thụy Sĩ, Úc, Thụy Điển, tỷ trọng 2016, tới tháng cuối cả rổ có số. M4: thay đổi 12 tháng của M, Newey–West 12 trễ. Giai đoạn: 2006–2014, 2015–2021, 2022–2024, 2025–2026.

**Khoảng mức độ ghi trong thẻ** là nhỏ nhất và lớn nhất của E, E2, E3, E4, M, M2, M3 (cả giai đoạn). Trái dấu thì để trống.

**Phải ra số không:** (1) USD từ trưa hai ngày trước tới trưa hôm trước ngày họp, theo x; (2) thay đổi chênh lệch của tháng SAU, trong hồi quy M có cả tháng này. Hỏng nếu p dưới 0,05.

**So với ngày thường:** hồi quy E trên các ngày thứ Ba và thứ Tư không họp, chỉ để so.

**Ngoài mẫu:** ước M tới 12/2021, đoán thay đổi từng tháng 2022–2026 khi đã biết chênh lệch; so với câu "USD đứng yên". Báo cả tổng cộng dồn.

**Kể lại, không ước:** 1/4 tới 30/4/2025; từ 15/9/2026 tới ngày mới nhất. Đếm: trong các tháng chênh lệch đổi từ 0,1 điểm, bao nhiêu phần trăm USD đi cùng chiều.

**Hướng bị coi là sai** nếu hệ số E bằng 0 hoặc âm, hoặc khoảng 95% của cả E và E3 chứa 0; hoặc M âm ở từ hai trong bốn giai đoạn nhỏ.

Hai thẻ dùng chung lợi suất và lãi suất của Fed; không tính là bằng chứng độc lập của nhau.
