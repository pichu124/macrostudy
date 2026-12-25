# Cách đo, ghi trước khi tính

Thẻ 13 "Chi tiêu dịch vụ của hộ gia đình Việt Nam" và thẻ 14 "Nhu cầu mầm non tư". Viết xong, lấy mã SHA-256 rồi mới chạy phép ước lượng đầu tiên. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước khi viết

Không phải phép thử mù. Tôi đã đọc bảng thô của Khảo sát mức sống dân cư (KSMS) 2010–2024 theo nhóm thu nhập, thành thị và nông thôn; số bán lẻ, CPI, khách quốc tế, thu nhập 11 tháng 2026; tỷ suất sinh thô 2015–2025; dân số 0–4 tuổi của điều tra 1/4/2024. Tôi đã nhẩm: năm 2024 nhóm giàu nhất chi dịch vụ gấp khoảng 6–7 lần nhóm nghèo nhất, tỷ lệ thu nhập khoảng 7,4 lần; nhóm 3–5 tuổi giảm chừng 10% từ năm học 2025–2026 tới 2028–2029. Chưa chạy hồi quy nào, chưa cộng số trẻ theo từng năm bằng số Ngân hàng Thế giới.

Đã thấy lỗi in ở bảng KSMS: năm 2020 và 2022, các khoản chi cộng lại không bằng tổng in cùng cột.

## 1. Câu hỏi

- Q1: thu nhập thực cao hơn 1% thì chi dịch vụ cao hơn bao nhiêu %?
- Q2: doanh thu dịch vụ 2026 tăng bao nhiêu do giá, do khách quốc tế, phần nào thu nhập giải thích được?
- Q3: số trẻ 3–5 tuổi và 0–5 tuổi thay đổi thế nào tới 2030, chỉ từ số đã sinh?
- Q4: miễn học phí trường công có kéo trẻ khỏi trường tư không?

## 2. Thẻ 13: cách đo

Dịch vụ (hẹp) = ăn uống ngoài gia đình + giáo dục + văn hóa, thể thao, giải trí. Dịch vụ (rộng) = hẹp + y tế + đi lại, bưu điện + khác. Thu nhập và chi đều tính theo đầu người một tháng.

- **Luật loại năm**: ở mỗi nhóm thu nhập, "ăn uống, hút" cộng "không phải ăn uống" phải bằng tổng in, lệch không quá 2%. Năm nào có nhóm lệch hơn thì bỏ khỏi cách chính; vẫn báo kết quả khi giữ lại.
- **A, cách chính**: hồi quy log(chi dịch vụ) theo log(thu nhập), 5 nhóm × các năm qua được luật, có hằng số riêng cho từng năm. Hằng số năm hút hết lạm phát chung, nên hệ số là so giàu với nghèo cùng năm. Khoảng không chắc: bỏ lần lượt từng năm và từng nhóm, lấy thấp nhất và cao nhất.
- **B, cách kiểm 1**: đổi theo thời gian. Cả nước, thành thị, nông thôn, 2010 → 2024: log(chi thực) chia log(thu nhập thực), đều trừ CPI chung. Báo thêm 2010 → 2018 để tránh dịch.
- **C, cách kiểm 2**: chênh thành thị – nông thôn từng năm: log tỷ lệ chi chia log tỷ lệ thu nhập.
- **Phép thử phải ra số không**: lương thực (gạo) làm như A phải gần 0 (dưới 0,2). Nếu gạo cũng tăng mạnh theo thu nhập thì phép đo hỏng.
- **Mức độ ghi trong thẻ** = từ thấp nhất tới cao nhất của A, B cả nước, C bình quân, với dịch vụ hẹp.
- **2026**: tăng danh nghĩa chia chỉ số giá đúng nhóm; phần khách quốc tế tính trần bằng xuất khẩu dịch vụ du lịch đổi ra đồng; phần thu nhập = thu nhập thực × mức độ. Phần còn lại không gán cho nguyên nhân nào.

**Thế nào là sai**: A dưới 0,3, hoặc dấu âm ở B hay C.

Hạn chế biết trước: A so người giàu với người nghèo, không phải cùng một người khi thu nhập tăng; giá riêng của dịch vụ không tách được ở B.

## 3. Thẻ 14: cách đo

- Số sinh năm t = tỷ suất sinh thô (Cục Thống kê) × dân số (Ngân hàng Thế giới).
- Trẻ 3–5 tuổi của năm học S–S+1 = số sinh năm S−5, S−4, S−3. Trẻ 0–5 tuổi cuối năm Y = số sinh Y−5 … Y. Không trừ tử vong và di cư.
- Số sinh 2026 trở đi chưa biết: kịch bản cao giữ bằng 2025, kịch bản thấp giảm 3% mỗi năm.
- **Cách kiểm**: dân số từng tuổi của Ngân hàng Thế giới, trung bình giữa hai năm S và S+1.
- **Phép thử phải ra số không**: cộng số sinh từ 1/4/2019 tới 31/3/2024 rồi so với 7.593.629 trẻ 0–4 tuổi của điều tra 1/4/2024. Lệch quá 5% thì không dùng mức tuyệt đối, chỉ dùng phần trăm thay đổi.
- **Mức độ ghi trong thẻ**: phần trăm đổi của nhóm 3–5 tuổi từ năm học 2025–2026 tới 2028–2029, theo hai cách.
- Trường công: so tỷ lệ trẻ ngoài công lập trước và sau năm học 2025–2026, cả nước và TP.HCM; Hàn Quốc 2013–2018 (Ngân hàng Thế giới). Không đủ để tách nguyên nhân nên không ghi mức độ.

**Thế nào là sai**: hai cách ra hai hướng khác nhau; hoặc tỷ lệ trường tư tăng sau khi trường công miễn học phí thì hướng (−) bị nghi ngờ và phải ghi rõ.
