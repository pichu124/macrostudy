# Cách đo, ghi trước khi tính

Thẻ 11 (nợ xấu, nguyên nhân: tín dụng bất động sản tăng nhanh) và thẻ 12 (doanh số nhà ở, nguyên nhân: lãi suất vay mua nhà). Tệp này lấy mã SHA-256 trước phép ước lượng đầu tiên, sau đó không sửa. Làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước

- Đã đọc toàn bộ số Việt Nam dùng trong hai thẻ: giao dịch theo quý 2022–2026, nợ xấu 2008–2024 của World Bank, dư nợ và nợ xấu bất động sản, lãi suất vay. Phần Việt Nam **không phải phép thử mù**, chỉ để kể và đối chiếu.
- Đã đọc các nghiên cứu của IMF và Fed: tín dụng bùng nổ đi trước khủng hoảng, trễ 5–17 quý; ở Mỹ lãi suất vay nhà tăng 1 điểm thì cầu giảm khoảng 10%, số nhà bán giảm khoảng 6%.
- Số nhiều nước (World Bank, IMF FSI, Eurostat, ECB) mới tải về và đếm số dòng, **chưa** xem giá trị, chưa vẽ, chưa chạy phép nào.

## 1. Câu hỏi

| Mã | Câu hỏi |
|---|---|
| A1 | Tín dụng/GDP tăng nhanh trong 3 năm thì tỷ lệ nợ xấu 1–5 năm sau tăng hay giảm? Mạnh nhất sau mấy năm? |
| A2 | Tỷ trọng cho vay bất động sản tăng trong 3 năm thì nợ xấu sau đó ra sao? |
| B1 | Lãi suất vay mua nhà tăng thì số nhà bán được và giá nhà đổi thế nào, cái nào trước, trễ mấy quý? |
| B2 | Đợt 2022–2023 ở châu Âu: đáy của số nhà bán và đáy của giá cách nhau mấy quý? |
| C | Việt Nam 2022–2026: lãi suất và giao dịch có đi ngược chiều nhau không? Chỉ kể, không suy ra độ lớn. |

## 2. Dữ liệu

- A: World Bank, theo nước và năm, 2000–2024: nợ xấu (FB.AST.NPER.ZS), tín dụng tư nhân/GDP (FS.AST.PRVT.GD.ZS), tăng trưởng GDP. IMF FSI: tỷ trọng vay nhà ở (FSRR_PT) và bất động sản thương mại (FSCR_PT).
- B: Eurostat, theo nước và quý: số nhà bán (prc_hpi_hsnq, tổng), giá nhà (prc_hpi_q, tổng, 2015=100). ECB MIR: lãi suất vay mua nhà mới, bình quân ba tháng trong quý; đồng tiền của nước đó.
- C: Bộ Xây dựng, Ngân hàng Nhà nước qua văn bản và báo. Số suy ra từ tỷ lệ phần trăm thì đánh dấu.

## 3. Cách đo

**A1, chính.** Với h = 1..5: [nợ xấu(t+h) − nợ xấu(t)] = a_nước + b_năm + β_h × [tín dụng/GDP(t) − tín dụng/GDP(t−3)] + sai số. Sai số chuẩn gom theo nước. Bỏ nước có dưới 8 năm nợ xấu; bỏ quan sát có nợ xấu trên 40% hoặc tín dụng/GDP đổi quá 50 điểm trong 3 năm. Kết quả viết cho +10 điểm tín dụng/GDP, khoảng 95%.

**A1, kiểm.** (1) chỉ nước không thuộc nhóm thu nhập cao; (2) bỏ t từ 2005 tới 2008, để xem kết quả có dựa hết vào một cuộc khủng hoảng không.

**A2.** Như A1, thay biến giải thích bằng thay đổi 3 năm của tỷ trọng vay nhà ở, rồi của bất động sản thương mại (điểm %), nợ xấu lấy từ FSI (FSANL_PT). Bỏ nước dưới 6 năm. Dưới 25 nước thì coi là không đủ.

**B1, chính.** Với k = 0..6: Δ4 ln(số nhà bán)(t) = a_nước + β_k × Δ4 lãi suất(t−k) + sai số; Δ4 là so cùng quý năm trước. Làm y như vậy với giá nhà. Bỏ các quý 2020Q1–2021Q4 của vế trái vì dịch. Sai số chuẩn gom theo cả nước và quý. Đọc: k nào β âm mạnh nhất với số bán, k nào với giá.

**B1, kiểm.** Thêm hiệu ứng từng quý, tức chỉ so nước này với nước kia trong cùng quý.

**B2.** Mỗi nước: tổng 4 quý của số nhà bán, tìm đỉnh trong 2021Q1–2022Q4 và đáy trong 8 quý sau đỉnh; với giá cũng vậy. Ghi trung vị khoảng cách giữa hai đáy và mức giảm từ đỉnh tới đáy.

**C.** Tính số giao dịch so cùng kỳ của các quý có số, và đếm số quý cùng dấu với dự đoán. Không hồi quy.

## 4. Phép thử phải ra số không

- A: thay đổi nợ xấu **trước** đợt tín dụng, [nợ xấu(t−3) − nợ xấu(t−5)], hồi quy lên thay đổi tín dụng t−3 tới t. Khác không thì chiều ngược (nợ xấu cũ làm ngân hàng ngại cho vay) đang lẫn vào.
- B: số nhà bán hôm nay hồi quy lên thay đổi lãi suất của **năm sau**, Δ4 lãi suất(t+4). Khác không thì kinh tế chung hay tính tự lặp của chuỗi đang lẫn vào.

Cùng ngưỡng: khoảng 95% chứa số không là qua.

## 5. Thế nào là sai

- Thẻ 11 sai hướng nếu β ở h = 3..5 âm rõ (khoảng 95% nằm dưới không).
- Thẻ 12 sai hướng nếu β của số nhà bán dương rõ ở k = 0..3. Câu "lượng đổi trước giá" sai nếu giá chạm đáy cùng lúc hoặc sớm hơn số bán ở quá nửa số nước.
- Kiểm khác dấu với phép chính, hoặc phép thử số không hỏng: không nâng bậc, và nói rõ trong thẻ.

## 6. Độ lớn cho Việt Nam

Không lấy β của nước khác làm mức độ trong thẻ. Việt Nam chỉ có hai đợt lên xuống, nên dự định để trống mức độ ở cả hai thẻ.
