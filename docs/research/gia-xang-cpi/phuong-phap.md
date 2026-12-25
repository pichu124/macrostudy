# Cách đo, ghi trước khi tính

Hai thẻ mẫu: thẻ 2 "Giá xăng dầu bán lẻ Việt Nam" (nguyên nhân: Brent, USD/VND, thuế) và thẻ 3 "CPI Việt Nam" (nguyên nhân: giá xăng dầu bán lẻ).

Tệp này viết xong và lấy mã SHA-256 **trước khi chạy bất kỳ phép ước lượng nào**. Sau đó không sửa một chữ. Nếu phải làm khác, ghi có ngày giờ ở tệp riêng `phuong-phap-ghi-them.md`, để mã của tệp này còn đúng.

## 0. Tôi đã thấy gì trước khi viết

Nói rõ để không ai nghĩ đây là phép thử "mù" hoàn toàn. Trước khi viết tôi đã:

- đọc bảng dữ liệu thô: giá bán lẻ, Brent, CPI, câu nói của Cục Thống kê;
- đọc kết quả bản nháp cũ trong bản thiết kế: dầu +10% đi cùng CPI khoảng +0,3 điểm % sau 3 tháng (2014 – 3/2025), và quy luật đó giải thích khoảng 1,6 trong 2,1 điểm % của năm 2026;
- thấy các số người gom dữ liệu tự chia: quyền số xăng dầu 4,19% và 3,59%; tỷ lệ xăng trên Brent theo năm 2015–2020 từ 0,31 đến 0,92;
- thấy câu của Cục Thống kê: xăng dầu +10% thì CPI +0,36 điểm %;
- thấy và nhẩm ba lần đổi thuế: 1/1/2023 khớp đúng từng đồng; 1/7/2026 và 1/11/2026 giá đổi khoảng 0,94 lần so với phép tính thuế đơn giản. Ba lần này **không còn là phép thử mù**;
- thấy phép cộng thuế 1/1/2027 của người khác (khoảng +5.800 đến +6.000 đồng/lít xăng).

Chưa ai trong nhóm chạy hồi quy trên giá bán lẻ từng kỳ. Phần đó là mù thật.

## 1. Câu hỏi đúng từng chữ

| Mã | Câu hỏi |
|---|---|
| Q1 | Brent (USD/thùng) tăng 10% và ở yên mức mới, tỷ giá và thuế không đổi, thì giá trần bán lẻ xăng E5, xăng 95 và dầu diesel tăng bao nhiêu %, bao nhiêu đồng/lít? Sau mấy tuần thì được một nửa và chín phần mười? |
| Q2 | USD/VND tăng 1%, Brent tính bằng USD và thuế không đổi, thì giá bán lẻ tăng bao nhiêu %? |
| Q3 | Mỗi loại thuế (môi trường, tiêu thụ đặc biệt, giá trị gia tăng, nhập khẩu) đổi thì giá bán lẻ đổi bao nhiêu đồng/lít? So với phép tính theo luật thì được mấy phần? |
| Q4 | Giá xăng dầu bán lẻ tăng 10% và ở yên mức mới thì mức CPI cao thêm bao nhiêu điểm %: (a) ngay trong tháng, (b) cộng dồn sau 3, 6, 12 tháng? Phần lan sang giá khác (vòng hai) là bao nhiêu? |
| Q5 | Năm 2026, CPI so cùng kỳ tăng từ 12/2025 đến đỉnh rồi giảm đến 11/2026: xăng dầu giải thích bao nhiêu điểm %, còn lại bao nhiêu? |

## 2. Định nghĩa

- **P**: giá trần bán lẻ, đồng/lít, gồm thuế.
- **v** thuế giá trị gia tăng; **m** thuế môi trường, đồng/lít; **s** thuế tiêu thụ đặc biệt; **e** phần cồn không chịu thuế môi trường: E5 là 0,05; E10 là 0,10; còn lại là 0.
- **Giá trước thuế** N = [P/(1+v) − m·(1−e)] / (1+s). N vẫn gồm thuế nhập khẩu, chi phí, lợi nhuận định mức và khoản trích hay chi quỹ bình ổn, vì không có chuỗi riêng cho các khoản đó.
- **Brent quy ra đồng/lít** B = USD/thùng × tỷ giá / 158,987.
- **Nêm thuế** T = (1+v)·(1+s): một đồng tăng ở N thành T đồng ở P.
- **Cửa sổ giá thế giới của một kỳ**: từ ngày của kỳ trước tới hôm trước kỳ này. Kỳ 19/11/2026 lấy đúng 12–18/11.
- Tỷ giá ngày: nối thẳng giữa các bình quân tháng của Ngân hàng Thế giới (đặt ở giữa tháng).
- Brent ngày: EIA, dừng ở 8/6/2026. Vì vậy mọi phép tính theo kỳ và theo tuần dừng ở kỳ 4/6/2026. Phép tính theo tháng đi tới 10/2026, chạy **hai lần** với ECB và INSEE, không chọn bên nào.
- Đổi về cùng thước đo: "% giá bán lẻ cho mỗi +10% Brent" ở hai điều kiện: bình quân năm 2025, và tháng 12/2026.

## 3. Q1: Brent tới giá bán lẻ. Năm cách

**1A. Tính theo công thức luật.** Không có chuỗi giá xăng thành phẩm thế giới, nên tính hai cận. Cận thấp: xăng thành phẩm tăng đúng số USD của Brent, tức là phần chênh lọc dầu đứng yên. Cận cao: xăng thành phẩm tăng cùng số % với Brent. Tỷ trọng giá thế giới lấy từ nguồn đã mở (21/9/2022: 61,13–64,71% với xăng, 79,87% với diesel). Tính cho 2019, 21/9/2022, 2025, 12/2026.

**1B. Hồi quy theo kỳ điều hành (cách chính).** ΔN(kỳ t) = a + b0·ΔB(t) + b1·ΔB(t−1) + b2·ΔB(t−2) + sai số, đơn vị đồng/lít cả hai vế. Tổng b là số đồng giá trước thuế đổi khi Brent đổi một đồng.
- Gộp kỳ: chỉ giữ kỳ cách kỳ giữ trước từ 5 ngày trở lên (năm 2026 có kỳ cách nhau 1–2 ngày).
- Mẫu chính: 6/2018 đến 31/12/2025, tức là **trước** cú sốc 2026. Mẫu phụ: thêm tới 4/6/2026.
- Mặt hàng chính: E5 (đủ kỳ, không gãy) và diesel. Xăng 95 là phụ.
- Sai số chuẩn Newey–West 6 kỳ; kèm lấy mẫu lại theo khối (8 kỳ, 2.000 lần).

**1C. So từng đợt.** Tìm đỉnh và đáy của Brent bằng luật cứng: bình quân 10 ngày, mỗi lần đảo chiều từ 20% là một đợt. Với mỗi đợt, lấy thay đổi của N (đo 14 ngày sau đỉnh hoặc đáy) chia cho thay đổi của B. Báo trung vị, nửa giữa, riêng đợt lên và đợt xuống.

**1D. Theo tuần.** Lưới tuần thứ Hai tới Chủ nhật, giá đang áp dụng cuối Chủ nhật. Δln N theo Δln B của tuần này và 12 tuần trước, cộng dồn dần. Kèm phép chiếu cục bộ (hồi quy riêng cho từng khoảng 0–12 tuần). Từ đây lấy số tuần để đạt 50% và 90% mức của tuần 12.

**1E. Theo tháng, bằng số của Cục Thống kê.** Mức đổi giá xăng dầu mà cơ quan này nêu (từ 10/2015) theo Δln B tháng này và hai tháng trước. Đây là nguồn giá khác với 1B. Kèm bảng năm 2015–2020 của họ.

**Phép thử giả:** Brent của 1 và 2 tuần *sau* không được giải thích giá hôm nay. Nếu có thì cửa sổ thời gian đặt sai.
**Thử ngoài mẫu:** ước tới 12/2025, đoán các kỳ 1–6/2026. Phải tốt hơn câu đoán "giá không đổi".

## 4. Q2: USD/VND. Bốn cách

**2A. Công thức:** mọi khoản tính bằng USD đều nhân tỷ giá, nên +1% tỷ giá bằng tỷ trọng giá thế giới × 1%, cộng phần chi phí về cảng.
**2B. Hồi quy tháng** Δln N theo Δln Brent (USD) và Δln tỷ giá tách riêng. Thử hai câu: hệ số tỷ giá có khác 0 không, và có khác hệ số Brent không.
**2C. So từng đợt:** các khoảng 3 tháng có tỷ giá đổi từ 3% trở lên, lấy phần giá mà riêng Brent không giải thích được.
**2D. Thi khớp:** mô hình 1B chạy với Brent tính bằng đồng và với Brent tính bằng USD nhân tỷ giá cố định, cái nào sai ít hơn.
Tính luôn **mức nhỏ nhất dữ liệu có thể phát hiện**. Nếu mức này lớn hơn con số của công thức thì phải kết luận "dữ liệu không tách được", không được nói "tỷ giá không có tác động".

## 5. Q3: thuế. Bốn cách

**3A. Phép tính luật**, đồng/lít, cho từng thuế ở mức giá trước lúc đổi.
**3B. Kỳ chỉ đổi thuế** (giá đổi lúc 0 giờ, không phải kỳ thường): 1/1/2019, 1/1/2023, 1/7/2025, 1/7/2026, 1/11/2026. Tỷ lệ = mức đổi thật / mức tính theo luật.
**3C. Lấy diesel làm nhóm so sánh**, vì diesel không chịu thuế tiêu thụ đặc biệt: 1/7/2026 và 1/11/2026.
**3D. Kỳ đổi thuế lẫn với giá thế giới** (1/4/2022, 11/7/2022, 26/3/2026): trừ phần do Brent theo mô hình 1B rồi mới tính tỷ lệ. Kèm một hồi quy chung trên mọi kỳ: ΔP theo Brent và theo mức thuế tính sẵn; hệ số của thuế bằng 1 nghĩa là truyền trọn.
Thuế nhập khẩu không có mức bình quân thật, chỉ báo **khoảng** từ 0 tới mức MFN.
**1/1/2027:** lấy giá 24/12/2026, tính bốn trường hợp: mọi ưu đãi hết hạn, chưa kể thuế nhập khẩu; như trên cộng thuế nhập khẩu ở mức cao nhất; phương án 1; phương án 2 của Bộ Tài chính. Rồi đổi ra CPI.

## 6. Q4: xăng dầu tới CPI. Sáu cách

**Chuỗi xăng dầu F** (% so tháng trước): lấy số Cục Thống kê nêu cho "xăng dầu". Tháng không nêu thì ghép từ xăng và diesel theo tỷ lệ ước ở những tháng có đủ ba số. Vẫn thiếu thì dùng bình quân tháng của giá trần. Bản phụ: chỉ dùng giá trần, không dùng số Cục Thống kê.

**4A. Quyền số:** 10% × quyền số xăng dầu.
**4B. Điểm đóng góp Cục Thống kê công bố.** Nói trước: 4A đang tính *từ* 4B, nên hai cách này chỉ là **một** nguồn. Để có cách đo thứ hai thật sự khác: hồi quy nhóm giao thông theo giá trần của Bộ Công Thương, nhân quyền số giao thông đã công bố.
**4C. Hồi quy tháng (cách chính):** CPI so tháng trước = 12 biến tháng + biến Tết + b0·F(t) + b1·F(t−1) + b2·F(t−2) + b3·F(t−3). Mẫu chính: từ 5/2018 (đủ giá trần) tới 11/2026. Cộng b0..b3 là tác động sau 3 tháng. Newey–West 6 tháng, kèm lấy mẫu lại theo khối.
**4D. Phép chiếu cục bộ** 0–12 tháng.
**4E. Tháng biến động lớn:** mọi tháng |F| ≥ 8%. CPI tháng đó trừ trung vị cùng tháng ở các năm không có biến động lớn, chia cho F.
**4F. Biến công cụ:** dùng Brent và mức thuế đổi để đoán F, rồi dùng F đoán được. Loại bớt khả năng thứ khác cùng đẩy cả xăng lẫn CPI.
**Vòng hai:** chạy lại 4C với CPI đã bỏ phần xăng dầu, và với lạm phát cơ bản (tách trước và sau 2/2021 vì đổi định nghĩa).
**Biến Tết:** phần của kỳ 7 ngày trước tới 7 ngày sau mùng một rơi vào từng tháng; ngày Tết tính bằng lịch âm trong mã, không gõ tay.

**Phép thử giả:** (i) F của tháng *sau* không được giải thích CPI tháng này; (ii) nhóm giáo dục và bưu chính viễn thông không được nhúc nhích ngay theo xăng; (iii) nhóm giao thông *phải* nhúc nhích.
**Kiểm chéo:** Brent thẳng tới CPI phải gần bằng Q1 × Q4.

## 7. Q5: năm 2026

- Đoạn tăng: từ CPI so cùng kỳ 12/2025 tới tháng cao nhất năm 2026. Đoạn giảm: từ đỉnh tới 11/2026, và riêng 10 → 11/2026. Kèm mức cộng dồn từ 12/2025 (không vướng nền năm trước).
- Phần xăng dầu trực tiếp = cộng (quyền số × F) của 12 tháng gần nhất, lấy hiệu giữa hai mốc. Tách phần tháng mới vào và phần tháng cũ rơi ra (nền so sánh).
- Phần xăng dầu gồm cả vòng hai: hệ số 4C **ước chỉ trên dữ liệu tới 12/2025**, áp vào F của 2026.
- Còn lại = thật trừ hai con số trên. Chia tiếp theo 11 nhóm hàng bằng quyền số đã công bố.
- Quyền số xăng dầu của rổ mới (từ 11/2025) chưa có số mở nguồn: dùng ba giá trị 3,59; 4,53 (chỉ thấy tóm tắt); và số suy từ nhóm giao thông. Báo cả ba.

## 8. Kiểm độ vững, làm hết và báo hết

| Thử gì | Q1 | Q4 |
|---|---|---|
| Độ trễ khác | 0, 1, 2, 4, 6 kỳ | 0, 1, 3, 6, 12 tháng |
| Bỏ năm | bỏ 2020; bỏ 2022; bỏ từng năm | bỏ 2020; bỏ 2022; bỏ 2026; bỏ từng năm |
| Chia đoạn | nhịp 15 ngày, 10 ngày, 7 ngày | trước và sau 8/2020 |
| Lên và xuống | tách ΔB dương và âm | tách F dương và âm |
| Cách khác | logarit thay vì đồng; xăng 95 | chuỗi F khác; từ 10/2015; thêm nhóm y tế, giáo dục, ăn uống |

## 9. Báo cáo ra sao

- Con số chính là cách chính (1B, 4C) ở mẫu chính. **Khoảng** là từ nhỏ nhất tới lớn nhất trong các cách, mỗi cách một con số ở cấu hình đã ghi trên. Kèm khoảng tin cậy 95% của cách chính.
- Các cách lệch nhau trên 1,5 lần thì phải nói rõ và tìm lý do.
- Không chọn cấu hình theo kết quả. Mọi cấu hình đã chạy đều có trong `ket-qua.json`.

## 10. Thế nào là hỏng, thế nào là sai

| Quan hệ | Phép đo coi là hỏng nếu | Quan hệ bị coi là sai nếu |
|---|---|---|
| Brent → giá bán lẻ | Brent tuần sau "giải thích" giá hôm nay (p < 0,05, và lớn hơn một phần năm tác động thật); hoặc đoán ngoài mẫu kém câu "giá không đổi" | Tổng tác động ≤ 0 hoặc khoảng 95% chứa 0 ở từ hai cách trở lên; hoặc Brent đổi từ 20% mà giá trước thuế đi ngược ở quá một phần ba số đợt |
| USD/VND → giá bán lẻ | Mức nhỏ nhất phát hiện được lớn hơn con số của công thức (khi đó: chỉ có luật đỡ, không có số liệu đỡ) | Hệ số tỷ giá âm rõ rệt (khoảng 95% nằm dưới 0) |
| Thuế → giá bán lẻ | Kỳ đổi thuế trùng kỳ thường và không tách được | Tỷ lệ truyền dưới 0,5 ở từ hai kỳ chỉ đổi thuế trở lên |
| Xăng dầu → CPI | F tháng sau "giải thích" CPI tháng này; nhóm giáo dục nhúc nhích ngay; nhóm giao thông không nhúc nhích | Cộng 3 tháng ≤ 0, hoặc khoảng 95% nằm hẳn dưới mức quyền số ở từ hai cách trở lên |
| Vòng hai | Khoảng 95% chứa 0: nói "chưa thấy rõ", không nói "không có" | CPI đã bỏ xăng dầu đi ngược chiều rõ rệt |

Dữ liệu biết trước là không tách được: thuế nhập khẩu thật; phần quỹ bình ổn; cầu hay cung làm Brent đổi; tác động của xăng với của các cú sốc cùng lúc (điện, nhà ở, thực phẩm) trong 2026.
