# Cách đo thẻ 6 (usd-vnd), ghi trước khi tính

Viết ngày 25/12/2026, lấy SHA-256 trước phép ước lượng đầu tiên. Làm khác đi thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Báo cáo ngoại hối 7/2026 của Bộ Tài chính Mỹ (phần Việt Nam), các dòng về tỷ giá trong báo cáo IMF 2024, 2025, tin Thanh Niên 2022–12/2026. Biết trước: 2022, 2024, 2025 đồng Việt Nam mất giá; 2026 giá USD ở ngân hàng giảm sâu rồi bật lại trong khi tỷ giá trung tâm liên tục lập đỉnh.
- Vài dòng đầu và cuối của các tệp số. **Chưa** vẽ, chưa hồi quy. Hướng dương là điều đã đoán trước, nên phép thử có giá trị nằm ở phần "phải ra số không", so với nước khác, và từng giai đoạn.

## Dữ liệu (tháng)
- VND: bình quân tháng của Ngân hàng Thế giới tới 8/2026, nối 9–11/2026 bằng chỉ số giá USD của Cục Thống kê. Kiểm: chính chỉ số giá USD của Cục Thống kê. Không dùng số IMF bình quân vì đó gần tỷ giá trung tâm.
- USD thế giới: chỉ số USD rộng của Fed (H.10), bình quân tháng tự tính từ số ngày, từ 1/2006. Rổ này có cả VND nhưng tỷ trọng nhỏ. Kiểm: chỉ số các nước giàu, không có VND.
- Tiền nước khác: H.10 (Thái Lan, Malaysia, Singapore, Hàn Quốc, Đài Loan, Ấn Độ, Trung Quốc, Hồng Kông).
- Lãi suất: Mỹ 3 tháng (OECD); Việt Nam lãi suất tiền gửi (IMF, dừng 12/2023). Dùng chung với thẻ 4, 5, 7.
- Dự trữ ngoại hối: IMF, tháng, dừng 5/2025. Nhập khẩu: Cục Thống kê.

Mọi mức thay đổi là 100·Δln, tăng nghĩa là VND mất giá hoặc USD mạnh lên.

## Quan hệ 1: USD thế giới → USD/VND
- **1A (chính):** ΔVND(t) = a + tổng b_k·ΔUSD(t−k), k = 0..3, mẫu 1/2016–11/2026. Báo b_0 và tổng 4 tháng. Newey–West 6.
- **1B:** như 1A, dùng chỉ số USD các nước giàu.
- **1C:** như 1A, VND đo bằng chỉ số giá USD của Cục Thống kê.
- **1D:** thay đổi 12 tháng theo thay đổi 12 tháng, Newey–West 12.
- **1E:** như 1A với k = 0..6.
- **1F:** như 1A, hồi quy Huber (chống số lạ).
- Giai đoạn, cách 1A: 2007–2015; 2016–2021; 2022–2026.
- Nước khác: 1A cho từng đồng tiền, 2016–2026, và độ lệch chuẩn thay đổi tháng.

## Vì sao hồi quy tháng dễ trông yếu giả tạo
Khi Ngân hàng Nhà nước giữ giá, sức ép không hiện ra ở tỷ giá mà ở dự trữ. Vì vậy:
- đếm tỷ lệ tháng tỷ giá gần như đứng yên (|Δ| dưới 0,1%), từng giai đoạn;
- **1G, sức ép:** ΔVND(t) − 100·Δln(dự trữ)(t) theo ΔUSD, k = 0..3, 1/2016–5/2025. Không đưa vào mức độ: dự trữ tính bằng USD tự giảm khi USD lên, và cách cộng này là quy ước.

## Quan hệ 2: chênh lệch lãi suất → USD/VND
Chênh lệch D = lãi suất 3 tháng Mỹ − lãi suất tiền gửi Việt Nam (điểm %).
- **2A (chính):** ΔVND từ t tới t+3 = a + c·D(t) + b·ΔUSD từ t tới t+3; 1/2016–12/2023. Newey–West 6.
- **2B:** ΔVND(t) theo tổng ΔD(t−k), k = 0..3, có ΔUSD cùng các trễ đó; cùng mẫu.
- **2C:** như 2A, chân trời 12 tháng, Newey–West 12.
- Kiểm: mẫu 2007–2023; bỏ ΔUSD.

## Phải ra số không
1. ΔUSD của 1–3 tháng SAU, thêm vào 1A: tổng phải gần 0.
2. Đồng Hồng Kông (neo cứng thật) chạy 1A phải ra gần 0.
3. Dịch vòng chuỗi ΔUSD đi k tháng (12 tới n−12): hệ số thật phải nằm ngoài 95% các số dịch vòng.
4. Quan hệ 2: D của Việt Nam không được đoán đồng baht 3 tháng sau (sau khi trừ ΔUSD).

## Ngoài mẫu và từng năm
- Ước 1A trên 2016–2021, đoán cộng dồn từng năm 2022, 2023, 2024, 2025, 11 tháng 2026; so với thật.
- Từng năm: thay đổi VND từ bình quân tháng 12 năm trước tới tháng 12 (2026: tới tháng 11), và USD cùng kỳ. Năm nào đi lệch thì kể lý do theo nguồn, không ước thêm.

## Dự trữ
Dự trữ mới nhất tìm được chia cho nhập khẩu bình quân tháng gần đây. Không có số cuối năm 2026 thì nói không có.

## Luật ghi mức độ và luật sai
- Quan hệ 1: mức độ là nhỏ nhất và lớn nhất của tổng 1A–1F (2016–2026). Để trống nếu khoảng 95% của 1A chứa 0, hoặc có cách nào trái dấu.
- Quan hệ 2: tương tự với 2A, 2B, 2C (2B, 2C đơn vị khác nên chỉ xét dấu); mức độ chỉ ghi nếu 2A không chứa 0 ở cả hai mẫu.
- Quan hệ 1 **sai** nếu tổng 1A bằng 0 hoặc âm, hoặc âm ở cả hai giai đoạn 2016–2021 và 2022–2026.
- Quan hệ 2 **sai** nếu c âm và khoảng 95% nằm hẳn dưới 0 ở 2A.
- Phép đo **hỏng** nếu phép thử số 1 có p dưới 0,05 hoặc số 3 không phân biệt được.
