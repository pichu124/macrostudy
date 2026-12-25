# Cách đo cho thẻ 1 "Giá dầu Brent", ghi trước khi tính

Tệp này viết xong và lấy mã SHA-256 trước khi chạy phép ước lượng đầu tiên. Sau đó không sửa. Làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước khi viết

- Vài con số về năm 2026 trong tóm tắt tìm kiếm và văn bản IMF: đỉnh khoảng 126 USD cuối tháng 3, xuống 68 USD sau thỏa thuận giữa tháng 6, bình quân tháng 10 là 124, tháng 11 là 96, giữa tháng 12 dưới 95. Phần năm 2026 vì vậy là **kể lại**, không phải phép thử.
- Bài 2018 của Caldara và Iacoviello nói cú tăng rủi ro địa chính trị chung làm giá dầu GIẢM khoảng 7% sau ba tháng. Bài của ECB (tóm tắt) nói tác động không có hệ thống và thường tan trong một quý.
- Tôi nhớ đại khái giá dầu các lần 1990, 1991, 2003, 2008, 2014, 2019, 2022. Vì thế danh sách chính lấy của người khác, không tự chọn.
- Chưa tính thay đổi giá quanh sự kiện nào.

## 1. Câu hỏi

| Mã | Câu hỏi |
|---|---|
| Q1 | Sau một đợt căng thẳng ở vùng dầu, Brent cao hơn lúc thường bao nhiêu % sau 0, 5, 20, 60, 120 phiên? |
| Q2 | Khi giá đã vọt lên, bao lâu thì mất một nửa phần tăng? Có nhanh hơn những lần giá vọt lên vì lý do khác không? |
| Q3 | Lần có mất nguồn cung thật khác lần không mất ra sao? |
| Q4 | Năm 2026 đi thế nào so với các lần trước? |

## 2. Dữ liệu

Brent giao ngay theo ngày của EIA (RBRTE), từ 20/5/1987: DBnomics tới 8/6/2026; kho công khai datasets/oil-prices trên GitHub (chép từ EIA, thuộc phạm vi công cộng) tới 22/12/2026. Kiểm hai bản có trùng nhau tới 8/6/2026 không. Không dùng số Finhay cho mức độ. Chỉ số GPR không tải được (trang của tác giả bị mạng chặn), nên dùng **danh sách ngày** in trong bài thay cho chỉ số.

## 3. Danh sách sự kiện, chốt trước khi xem giá

**L1, danh sách chính.** Mọi ngày ghi trong Hình 2 của bài "Measuring Geopolitical Risk" (IFDP 1222r1, bản 2022), tức những ngày báo chí nói nhiều nhất về chiến tranh. Luật lọc: nhãn nêu một nước hay vùng thuộc Trung Đông – Bắc Phi (cách chia của Ngân hàng Thế giới), Liên Xô/Nga hoặc vùng Kavkaz, và sau 20/5/1987. Ra 18 ngày:
1987-10-10, 1990-08-08, 1991-01-18, 1991-08-20, 1993-01-14, 1993-06-28, 1996-09-04, 1998-02-24, 1998-12-18, 2002-09-27, 2003-03-21, 2004-03-23, 2008-08-12, 2013-08-29, 2014-03-04, 2014-09-01, 2018-04-12, 2020-01-07.

**L0, nhóm so sánh.** Các ngày còn lại của cùng hình, tức căng thẳng ở nơi khác. Ra 16 ngày:
1989-12-21, 1991-08-09, 1994-02-08, 1999-03-25, 1999-12-28, 2001-09-12, 2001-10-09, 2004-08-03, 2005-07-08, 2006-08-11, 2007-05-01, 2009-12-29, 2011-05-03, 2015-11-17, 2016-07-16, 2017-08-22.

**L2, danh sách tự chọn, chỉ để phụ.** Ngày đầu của một cuộc tấn công lớn hoặc nội chiến làm gián đoạn xuất khẩu ở Trung Đông – Bắc Phi, Nga, hay đường tàu, mà L1 không có. Tôi chọn từ trí nhớ và đã biết đại khái giá đi đâu, nên kết quả dễ bị **phồng**: 2011-02-21 (Libya), 2019-09-16 (Abqaiq), 2022-02-24 (Ukraine), 2023-10-09 (Israel – Hamas), 2023-12-18 (Biển Đỏ), 2024-04-15 (Iran – Israel), 2024-10-01 (Iran – Israel), 2025-06-13 (Israel – Iran), 2026-03-02 (Mỹ, Israel – Iran).

**Mất nguồn cung thật** (từ khoảng 1 triệu thùng/ngày, kéo dài từ một tháng), xếp trước khi xem giá: 1990-08-08, 2003-03-21, 2011-02-21, 2026-03-02. Để riêng vì khó xếp: 1991-01-18 (nguồn đã mất từ trước), 2022-02-24 (mất ít hơn nỗi sợ). Còn lại là "không mất hoặc mất vài ngày". Abqaiq mất lớn nhưng ngắn nên thuộc nhóm này.

## 4. Cách tính

- Phiên 0: phiên đầu tiên từ ngày trong danh sách trở đi. Giá gốc: giá đóng của **5 phiên trước** phiên 0, vì báo đăng muộn và có khi vài ngày sau khi việc bắt đầu.
- Thay đổi tới phiên h: 100 × (giá phiên h / giá gốc − 1). h = 0, 5, 20, 60, 120. **Mốc chính: h = 20** (khoảng một tháng).
- "So với lúc thường": trừ trung bình (hoặc trung vị) của mọi cửa sổ cùng độ dài trong cả chuỗi.

**Cách A (chính):** trung bình 18 đợt L1 trừ trung bình mọi cửa sổ. Khoảng 95% và p bằng cách rút 10.000 lần 18 ngày ngẫu nhiên, cách nhau từ 20 phiên.
**Cách B:** như A nhưng dùng trung vị, đỡ bị một đợt lớn kéo lệch.
**Cách C:** L1 trừ L0: căng thẳng vùng dầu so với căng thẳng nơi khác, cùng nguồn danh sách, cùng kiểu tin. Khoảng 95% bằng rút lại có hoàn lại.
**Phụ:** L1 bỏ lần lượt từng đợt; L1 + L2; riêng L2; nhóm mất nguồn cung thật và nhóm không mất.

**Q2:** với đợt có đỉnh trong 20 phiên cao hơn giá gốc từ 10%, đếm số phiên từ đỉnh tới khi mất một nửa phần tăng (chặn ở 250 phiên). So với các lần giá vọt từ 10% trong 25 phiên ngẫu nhiên không có sự kiện.

**Q4:** bình quân tháng 1–12/2026; giá gốc là bình quân 20 phiên trước 28/2/2026; đỉnh, đáy, số phiên cao hơn giá gốc từ 20%.

## 5. Phép thử phải ra số không

1. L0 (căng thẳng nơi khác) không được làm giá TĂNG rõ (p hai phía dưới 0,05 và dương là hỏng).
2. Cửa sổ giả: dời cả 18 ngày L1 lùi 60 phiên rồi tính y như cũ. p dưới 0,05 là hỏng.

## 6. Thế nào là sai

- Cách A ở h = 20 ra số bằng 0 hoặc âm: câu "căng thẳng vùng dầu làm giá tăng" không được đỡ bởi danh sách sạch.
- Cách A dương nhưng p từ 0,10: hướng không được lên bậc nhờ phép thử này.
- Nhóm mất nguồn cung thật không cao hơn nhóm không mất ở h = 60: lời giải thích "nguồn cung mất thật mới giữ giá cao" không được đỡ.
