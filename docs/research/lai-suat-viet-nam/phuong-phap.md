# Cách đo thẻ 7 (lãi suất gửi) và thẻ 8 (lãi suất vay), ghi trước khi tính

Viết ngày 25/12/2026, lấy SHA-256 trước phép ước lượng đầu tiên. Làm khác đi thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Bảng thô lãi suất gửi và vay theo tháng của IMF (1992–2023), mắt thường đã thấy hai chuỗi cùng nhảy năm 2008, 2011, 2022. Phép tính thẻ 8 vì vậy **không mù về hướng**.
- Số năm của Ngân hàng Thế giới (Việt Nam), số tín dụng và huy động của Cục Thống kê 2021–2026, khoảng lãi suất bình quân Ngân hàng Nhà nước công bố 8/2024–9/2026.
- Tóm tắt một bài của ĐH Mở TP.HCM: lãi suất bán lẻ theo lãi suất thị trường 0,7–0,93.
- **Chưa** tính chênh lệch tín dụng – tiền gửi theo tháng từ số IMF, chưa chạy hồi quy nào.

## Dữ liệu
- IMF/IFS qua DBnomics, tháng: lãi suất gửi FIDR, vay FILR (tới 12/2023); tín dụng cho khu vực tư nhân 32D; tiền gửi không kỳ hạn 24; chuẩn tiền 35 (tới 11/2023); CPI. Lãi suất chính sách và lãi suất vay của Mỹ (cho phép thử giả).
- Ngân hàng Thế giới, năm, nhiều nước: FR.INR.DPST, FR.INR.LEND, tín dụng tư nhân/GDP, tiền rộng/GDP.
- Cục Thống kê: huy động và tín dụng tới một ngày. Báo dẫn Ngân hàng Nhà nước: khoảng lãi suất bình quân.
- Tháng thiếu thì để thiếu, không nối.

## Thẻ 7: chênh lệch → lãi suất gửi
Chênh lệch G(t) = tín dụng tư nhân so cùng kỳ (%) trừ tiền gửi (24+35) so cùng kỳ (%).
- **7A, chính:** D(t+6) − D(t) = a + b·G(t) + c·[D(t) − D(t−6)]. Mẫu 1/2002–11/2023 (trước 2001 chuỗi lãi suất gửi nhảy bậc). Báo b×10: điểm % lãi suất cho mỗi 10 điểm chênh lệch. Newey–West 12 tháng; lấy mẫu lại theo khối 12 tháng, 2.000 lần.
- **7B:** đổi 6 tháng của D theo đổi 6 tháng của G, cùng lúc.
- **7C:** đếm: tháng G thuộc phần ba cao nhất và phần ba thấp nhất, 6 tháng sau lãi suất tăng, đứng (đổi dưới 0,25 điểm) hay giảm. Liệt kê các đợt G cao mà lãi suất không tăng.
- **7D:** nhiều nước theo năm: đổi lãi suất gửi theo (Δln tín dụng/GDP − Δln tiền rộng/GDP), hiệu ứng nước và năm, sai số gộp theo nước. Bỏ quan sát có lãi suất trên 50% hoặc đổi quá 15 điểm.
- Kiểm: chân trời 3 và 12 tháng; thêm lạm phát; bỏ 2008; bỏ 2008–2012; trước và sau 2012.
- **Phép thử phải ra số không:** (i) G của Việt Nam không được đoán lãi suất chính sách Mỹ 6 tháng sau; (ii) G 12 tháng *sau* không được cùng chiều với mức đổi lãi suất đã qua.
- **2025–2026** là phần ngoài mẫu: chỉ so chiều.

## Thẻ 8: lãi suất gửi → lãi suất vay
- **8A, chính:** ΔL(t) = a + tổng b_k·ΔD(t−k), k = 0..6. Mẫu 1/2002–12/2023. Báo tổng tới 0, 3, 6 tháng. Newey–West 6; lấy mẫu lại theo khối 12 tháng, 2.000 lần.
- **8B:** đường dài L = a + b·D, rồi mô hình sửa sai số; báo b và số tháng để khép nửa khoảng lệch.
- **8C:** từng đợt: đỉnh và đáy của D cách nhau từ 2 điểm trở lên (đảo chiều từ 1,5 điểm mới tính đỉnh/đáy); đổi L từ đỉnh/đáy tới 3 tháng sau đỉnh/đáy kế, chia đổi D.
- **8D:** nhiều nước theo năm: ΔL theo ΔD và ΔD năm trước, hiệu ứng nước và năm; cùng luật bỏ số lạ.
- **8E:** 2025–2026: giữa khoảng lãi suất bình quân NHNN công bố, tháng 5/2025 và 9/2026.
- **Lên và xuống:** 8A tách ΔD dương, ΔD âm; thử hai tổng có bằng nhau. Kèm trung vị đợt lên, đợt xuống.
- Kiểm: 3 và 12 độ trễ; bỏ 2008; trước và sau 2012; chỉ 2012–2023.
- **Phép thử phải ra số không:** (i) ΔD của 1–3 tháng *sau* không được giải thích ΔL hôm nay; (ii) ΔD Việt Nam không được giải thích lãi suất vay của Mỹ.
- Người vay nhà: phép tính trả góp, không phải ước lượng.

## Thế nào là hỏng, là sai
- Hỏng: phép thử số không có p < 0,05 và lớn hơn một phần năm tác động chính.
- Thẻ 7 sai: b ≤ 0 hoặc khoảng 95% nằm hẳn dưới 0 ở hai cách trở lên. Khoảng 95% của 7A chứa 0 thì **để trống mức độ**.
- Thẻ 8 sai: tổng 6 tháng ≤ 0, hoặc khoảng 95% chứa 0 ở hai cách trở lên.
- Mức độ thẻ 8 là khoảng từ nhỏ nhất tới lớn nhất của 8A (tổng 6 tháng), 8B, 8C (trung vị), 8D, 8E. Báo hết mọi cấu hình.
