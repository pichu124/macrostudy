# Cách đo thẻ 26 (lãi suất liên ngân hàng) và thẻ 27 (trái phiếu doanh nghiệp), ghi trước khi tính

Viết ngày 25/12/2026, lấy SHA-256 trước phép tính đầu tiên. Làm khác đi thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước (không mù)
- Đã đọc hết các bài báo dẫn số liên ngân hàng 9/2022–12/2026 và thấy bằng mắt: lãi qua đêm nhảy mạnh hơn hẳn kỳ hạn 3 tháng; tháng 3/2024 hút tiền mà lãi vẫn giảm; tháng 2/2026 và 11/2026 bơm tiền mà lãi vẫn tăng; tháng 10/2026 lãi qua đêm dưới 1% còn lãi gửi vẫn cao.
- Đã thấy: 11 tháng 2022 trái phiếu riêng lẻ giảm 56%, ra công chúng giảm 60%; nhà đất chiếm 83,6% giá trị chậm trả ngày 17/3/2023.
- Chưa tính tỷ lệ, hệ số hay đếm lượt nào. Vì đã thấy số thô, các phép dưới đây chỉ là mô tả có luật cố định, không phải phép thử mù.

## Dữ liệu
- Bảng gõ tay từ bài báo dẫn Ngân hàng Nhà nước (một bài dẫn VIRA): ngày, lãi tiền đồng theo kỳ hạn. Không có chuỗi ngày chính thức (trang số liệu của Ngân hàng Nhà nước không mở được). Báo hay viết lúc lãi nhảy, nên **mẫu lệch về lúc căng**. Bài ghi khoảng thì lấy giữa. Bài chỉ ghi "trên 8%" thì không đưa vào.
- Tỷ giá USD/VND tháng: bảng của nhóm ty-gia-usd-vnd. Lãi gửi tháng IMF/IFS tới 12/2023: bảng nhóm lai-suat-viet-nam. Lãi gửi 6–12 tháng bình quân do Ngân hàng Nhà nước công bố: cùng nhóm.
- Trái phiếu: VBMA, FiinGroup, Bộ Tài chính, HNX, MBS qua báo và cổng Chính phủ. Các nguồn đếm khác nhau, không nối thành một chuỗi.

## Thẻ 26
- **26A, độ giật:** năm 2026, thấp nhất, cao nhất của lãi qua đêm và 3 tháng; tỷ số hai độ lệch chuẩn.
- **26B, lan sang kỳ hạn dài:** cặp số liền nhau cách không quá 45 ngày; độ dốc của đổi lãi 3 tháng theo đổi lãi qua đêm; phần trăm cặp cùng chiều. Lấy mẫu lại 5.000 lần theo cặp. Kiểm: 1 tháng, 6 tháng; bỏ số ngày 3/2/2026; hai nửa thời gian.
- **26C, bơm và hút:** mọi đợt mà chính bài báo ghi cả lượng bơm hoặc hút ròng và chiều lãi qua đêm trong cùng những ngày đó. "Đúng chiều" là bơm thì lãi giảm, hút thì lãi tăng. Báo số đúng trên tổng, khoảng Wilson 95%. Không báo mức độ vì Ngân hàng Nhà nước bơm đúng lúc lãi đang cao.
- **26D, sức ép tỷ giá:** bình quân lãi qua đêm các số trong tháng so với mức đổi USD/VND 3 tháng; tương quan hạng Spearman, lấy mẫu lại theo tháng. Kiểm: đổi 1 tháng, 12 tháng.
- **26E, báo trước lãi gửi:** (i) tháng có cả hai số trong 2022–2023: đổi lãi gửi 3 tháng sau so với đổi lãi qua đêm; quá ít thì chỉ kể; (ii) hai mốc 2025 và 9/2026: đổi lãi qua đêm, đổi lãi 3 tháng, đổi giữa khoảng lãi gửi 6–12 tháng.
- **Phép thử phải ra số không:** đổi lãi qua đêm không được đi cùng mức đổi *đã qua* của cặp trước (tự đoán ngược); và mức đổi 3 tháng của đồng baht không được giải thích lãi qua đêm mạnh bằng USD/VND.
- **Hỏng/sai:** khoảng 95% chứa 0, hoặc phép thử số không cũng ra rõ, thì để trống mức độ. Hướng "bơm thì lãi giảm" sai nếu dưới một nửa số đợt đúng chiều.

## Thẻ 27
- **27A, quy định:** phát hành bình quân tháng của riêng lẻ trước và sau 9/2022. **Nhóm so sánh:** trái phiếu ra công chúng, loại không thuộc Nghị định 65. Nếu ra công chúng giảm bằng hoặc hơn thì không được gán phần giảm cho Nghị định 65.
- **27B, ai kéo phục hồi:** phát hành của ngân hàng và nhà đất 2023, 2024 (tỷ trọng nhân tổng).
- **27C, nhà đất và chậm trả:** tỷ lệ chậm trả của nhà đất và của phần còn lại ngày 17/3/2023, tính từ số FiinGroup; hiệu và tỷ số. Một ảnh chụp, một đợt khủng hoảng, nên dù chênh lớn cũng không đưa vào mức độ của thẻ.
- **27D, lãi suất:** lãi phát hành bình quân các năm; khoảng lãi 2025 và 2026.
- **27E, đáo hạn và thu hồi:** giá trị đến hạn các năm; phần đã trả lại trong vụ Vạn Thịnh Phát.
- **Phép thử phải ra số không:** lấy quy định của trái phiếu riêng lẻ mà "giải thích" trái phiếu ra công chúng thì phải bằng 0; khác 0 nghĩa là có thứ khác kéo cả hai.
- **Hỏng/sai:** quy định siết mà phát hành riêng lẻ vẫn tăng nhanh hơn ra công chúng trong 12 tháng sau.
