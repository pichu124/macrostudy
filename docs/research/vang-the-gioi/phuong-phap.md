# Cách đo, thẻ 15 (gia-vang)

Viết ngày 25/12/2026, trước khi chạy phép ước lượng đầu tiên.

## Đã thấy gì trước khi viết

- Giá vàng tháng từ 6/2024 tới 11/2026 (vài chục dòng cuối của tệp) và giá ngày từ 12/2025 (Finhay). Biết trước: lên tới tháng 2/2026, xuống tới tháng 11, tháng 8 hồi lại.
- Lợi suất thực 10 năm mới nhất 2,87%; tin báo nói tháng 11 lợi suất thực tăng, USD mạnh lên.
- Nhận định trong WEO 4/2026 và 10/2026 của IMF, tóm tắt vài bài của IMF, Fed. Bài báo năm 2026 nói vàng "tách khỏi" lợi suất thực.
- Chưa vẽ, chưa tính tương quan nào. Dấu âm của quan hệ 1 và 2 là điều đã đoán trước; phép thử có giá trị là phần gãy từ 2022, ngoài mẫu và phần phải ra số không.

## Dữ liệu

- Vàng: bình quân tháng, World Bank Pink Sheet qua kho datasets/gold-prices, tới 11/2026.
- r: lợi suất thực 10 năm của Mỹ (trái phiếu chống lạm phát, H.15 của Fed), bình quân tháng, từ 2003. Đây là lãi suất thực dài hạn, không phải lãi suất Fed.
- d: chỉ số USD rộng của Fed (H.10), bình quân tháng, từ 1/2006.
- Kho vàng của ngân hàng trung ương: IMF IFS theo quý qua DBnomics, tới quý 2/2025, tổng hai nhóm nước (phát triển, đang phát triển). Chỉ có phần đã báo cáo.
- VIX theo ngày (CBOE) và S&P 500 bình quân tháng (Shiller), qua kho datasets trên GitHub.

## Quan hệ 1 và 2

y = 100·Δln(vàng), x1 = Δr (điểm), x2 = 100·Δln(d), theo tháng, 2/2006–11/2026.

- **A (chính):** y = a + b1·x1 + b2·x2, sai số Newey–West 3 trễ.
- **A2:** như A, hồi quy Huber, sai số bootstrap theo khối 6 tháng (hạt giống 15, 2.000 lần).
- **A3:** như A, thay đổi 3 tháng không chồng nhau.
- **A4:** mỗi biến đứng một mình (r từ 2/2003).
- **Giai đoạn:** 2006–2021 và 2022–11/2026; thêm 2024–11/2026. Thử gãy tại 1/2022: hệ số tương tác, cho từng b và cho a.
- **Ngoài mẫu:** ước A tới 12/2021, đoán cộng dồn từ 12/2021 tới 11/2026 khi biết trước r và d; so với thật. Phần thừa là phần hai biến này không giải thích.
- **Tương quan mức:** vàng (log) với r, 2006–2021 và 2022–2026, chỉ để kể vì sao người ta nói "vỡ".

**Phải ra số không:** (1) Δr và Δd của tháng SAU thêm vào A (tháng này vẫn có mặt); (2) dịch vòng: x lệch đi k tháng, k từ 12 tới n−12, hệ số thật phải nằm ngoài 95% giữa của các hệ số dịch.

**Coi là sai (từng quan hệ):** b của A bằng 0 hoặc dương; hoặc khoảng 95% của cả A và A2 chứa 0; hoặc b của 2022–2026 bằng 0 hoặc dương. **Coi là vỡ từ 2022:** hệ số tương tác khác 0 (p dưới 0,05) theo chiều về 0; nếu b không đổi mà a đổi thì gọi là "vẫn chạy, nhưng có lực khác đẩy lên".

**Mức độ ghi trong thẻ:** b của A cả giai đoạn và hai đầu khoảng 95%. Để trống nếu khoảng chứa 0.

## Quan hệ 3

m = lượng mua ròng mỗi quý (100 tấn) = thay đổi kho vàng. Quý 1/2010 – quý 2/2025. Bỏ các quý một nước khai gộp nhiều năm (Trung Quốc quý 2/2015); báo cả bản không bỏ.

- **C (chính):** y quý = a + g·m + b1·Δr + b2·%Δd, Newey–West 2 trễ.
- **C2:** không có Δr, Δd. **C3:** m của quý trước.
- **Chiều ngược:** m theo y quý trước.
- **Phải ra số không:** m của quý SAU thêm vào C.

**Coi là sai:** g bằng 0 hoặc âm ở cả C và C3. Số chỉ có phần đã báo cáo, nên dù ra sao cũng không ghi mức độ, trừ khi C rõ và phép thử qua.

## Lúc hoảng loạn (kể và đếm, không chấm bậc)

Đợt = ngày đầu VIX đóng cửa từ 40 trở lên, cách lần trước đó từ 40 trở lên ít nhất 180 ngày, từ 1990. Đo vàng: tháng của ngày đó so với tháng trước; ba tháng sau so với tháng trước. Đếm thứ hai: các tháng S&P 500 bình quân tháng giảm từ 5% trở lên, bao nhiêu tháng vàng lên. Giá ngày (Finhay) chỉ để kể vài đợt.

## Năm 2026

Lấy b của A, và b của 2022–2026, nhân với thay đổi r và d: 12/2025→2/2026, 2→11/2026, 9→11/2026. Phần còn lại là chưa giải thích.
