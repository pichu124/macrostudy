# Chấm độ tin cậy: thẻ 16 (vn-gia-vang) và thẻ 17 (usd-tu-do)

Chấm ngày 25/12/2026 theo mục 4.3 của bản thiết kế. Mã g… ở `bang-chung.json`, mã khác ở `ket-qua.json`. Số `F_` (Finhay) không dùng để chấm.

| Thẻ | Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|---|
| 16 | Nguồn cung bị siết → phần chênh vàng rộng ra | thấp | để trống | đang xét |
| 16 | Giá thế giới tăng nhanh → phần chênh vàng hẹp lại | rất thấp | để trống | đang xét |
| 17 | Phần chênh vàng rộng ra → phần chênh USD rộng ra | thấp | để trống | đang xét |
| 17 | Sức ép tỷ giá ngân hàng → phần chênh USD rộng ra | rất thấp | để trống | đang xét |

## Thẻ 16, quan hệ 1: nguồn cung
| | |
|---|---|
| Loại bằng chứng | Đợt chính sách có so sánh (vàng miếng với nhẫn); sáu đợt |
| Khởi điểm, trần | vừa, trần cao |
| Trừ | một bậc |
| Ra bậc | **thấp** |

- Ủng hộ: bán thẳng 6/2024, −16,3 điểm; chỉ 1,1% số tháng khác đổi lớn như vậy; nhẫn chỉ −2,4 (`Q1_ban_thang_2024_3t`, `Q1_ban_thang_2024_3t_nhan`). IMF và thanh tra nói cùng hướng (g18, g09).
- Ngược: đấu thầu 2013, +5,9 (`Q1_dau_thau_2013_3t`); ngừng đấu thầu cuối 2013, −4,3 (`Q1_ngung_thau_2013_3t`). Nghị định 24 và 232 gần 0. Vì vậy trừ một bậc.
- Chưa sai theo luật ghi trước, vì đợt 2024 hẹp lại và nhẫn không hẹp bằng.
- Mức độ trống: chỉ một đợt trúng, giá bán do Nhà nước đặt.
- Hiện nay: chưa thấy ai được cấp phép nhập (g07) và phần chênh rộng lại từ tháng 8, hợp hướng; nhưng tháng 8 hẹp mà nguồn cung chính thức chưa thấy đổi.

## Thẻ 16, quan hệ 2: giá thế giới
| | |
|---|---|
| Loại bằng chứng | Mô hình thống kê theo tháng, 2011–2026 |
| Khởi điểm, trần | thấp, trần vừa |
| Cộng, trừ | trừ một bậc: phép thử với giá tháng sau bị hỏng |
| Ra bậc | **rất thấp** |

- Cách chính −0,26 [−0,44 đến −0,08] (`2A_chinh`); giá độc lập cho −0,27 (`T_2_gia_doc_lap`).
- Không nâng: từ 6/2024 tổng hai tháng gần 0 (`2A_6_2024_2026`); phép thử với giá tháng sau hỏng: 0,11, sai số 0,01–0,22 không chứa 0 (`2_thu_thang_sau`), vì vậy hạ một bậc; nhẫn không rõ (`2D_nhan`); tháng 4–5/2025 đi ngược (g26).
- Mức độ trống: không cùng dấu ở ba giai đoạn, luật ghi trước không cho ghi.
- Hiện nay đang xét: 6 trong 6 tháng 7–12/2026 ngược chiều (`T_Q2_so_thang_nguoc_2026`), nhưng phép đo đã hỏng nên không ghi "đúng".

## Thẻ 17, quan hệ 1: phần chênh vàng
| | |
|---|---|
| Loại bằng chứng | Mô hình thống kê, 120 tháng; nhận định của Hải quan và một công ty chứng khoán |
| Khởi điểm, trần | hướng thấp, mức độ thấp; trần vừa |
| Trừ | bỏ mức độ sau khi soát |
| Ra bậc | hướng **thấp**, mức độ **để trống** |

- Cách chính 0,11 [0,06 đến 0,16]; dương ở ba giai đoạn; phép tháng sau p = 0,77.
- Không nâng: 21 trong 54 tháng vàng chênh cao mà USD thì không; đợt 6/2024 chỉ qua về hình thức; không có số về lượng USD đi mua vàng; có thể cùng một nỗi lo đẩy cả hai.
- Mức độ trừ vì giai đoạn cuối sai số chạm 0 (`3A_6_2024_2026`).
- Hiện nay đang xét: 5 trong 6 tháng cùng chiều nhưng nhiều tháng chỉ một bài; 12/2026 vàng chênh như 11/2025 mà USD chênh 0,2% thay vì 5,8%.

## Thẻ 17, quan hệ 2: sức ép tỷ giá
| | |
|---|---|
| Loại bằng chứng | So hai nhóm tháng, gần như chỉ là cùng lên xuống |
| Khởi điểm, trần | rất thấp, trần thấp |
| Ra bậc | **rất thấp** |

- Sát trần cao hơn xa trần 0,47 điểm, sai số chứa 0 (`4A_hieu_nw_ca_mau`); đo theo thay đổi ra dấu ngược (`4B_doi_cach_tran`).
- Hiện nay: 11/2025 hợp, 6/2026 chạm trần mà USD tự do rẻ hơn ngân hàng.

## Không độc lập
Hai thẻ dùng chung bài báo, giá vàng và giá USD ngân hàng. `noi_toi` của thẻ 16 trỏ sang thẻ 17 theo quan hệ 1 của thẻ 17, bậc thấp. Đọc hai thẻ không phải là có hai bằng chứng.

## Sau khi có người soát (25/12/2026)

- Máy đọc nhầm giá mua thành giá bán ở khoảng 290 bài báo cũ (phần lớn 2011–2019). Đã sửa `tinh/4_trich.py` và tính lại tất cả. Tháng 5/2024 từ 25,9% xuống 24,1%.
- Sau khi sửa, phép thử giá tháng sau có sai số 95% không chứa 0 (`2_thu_thang_sau`), tức phép đo quan hệ giá thế giới hỏng theo luật ghi trước. Hướng hạ còn rất thấp, hiện nay đang xét.
- Thẻ 17: bỏ mức độ của quan hệ vàng.
- Một số bằng chứng sửa thẳng trong `bang-chung.json` (g02, g11, thêm g63), không qua `8_bang_chung.py`.
