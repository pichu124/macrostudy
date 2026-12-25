# Chấm độ tin cậy cho thẻ 4 và thẻ 5

Chấm ngày 25/12/2026, theo mục 4.3 của bản thiết kế. Hướng và mức độ chấm riêng. Mã f… nằm trong `bang-chung.json`; mã 4…, 5… nằm trong `ket-qua.json`. Cách tính và điều "coi là sai" ghi trước trong `phuong-phap.md`; phép nghĩ ra sau nằm trong `phuong-phap-ghi-them.md` và không dùng để nâng bậc.

Đã sửa cùng ngày sau lượt soát độc lập: hướng của lạm phát từ "thấp" xuống "rất thấp" và bỏ mức độ; hiện nay của thẻ 5 từ "đúng" xuống "đang xét"; khoảng mức độ là sai số 95% của cách chính, không còn là khoảng giữa các cách tính.

| Thẻ | Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|---|
| 4 | Lạm phát Mỹ → lãi suất Fed (+) | rất thấp | để trống | đúng |
| 4 | Thất nghiệp cao hơn bình thường → lãi suất Fed (−) | vừa | thấp | đang xét |
| 5 | Lãi suất Mỹ so với nước khác → USD (+) | vừa | thấp | đang xét |

**Hiện nay:** đúng khi có quan sát từ 6/2026 khớp hướng; đang xét khi chưa kiểm được; gãy khi quan sát mới đi ngược.

## Thẻ 4, quan hệ 1: lạm phát → lãi suất Fed

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình thống kê cố tách nguyên nhân (cách A, B, C); lời Fed; nghiên cứu của Fed | Như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Trừ | Một bậc: phép đo trượt điều đã ghi trước là "coi là sai" | Bỏ hẳn |
| Ra bậc | **rất thấp** | **để trống** |

- **Điều "coi là sai" đã xảy ra:** phép dịch vòng ở bản gộp không phân biệt được số thật với số xáo trộn, ở cả A và C (`4_gia_dich_vong_A_lam_phat_gop`, `4_gia_dich_vong_C_lam_phat_gop`).
- Hai cách tính cho kết quả trái nhau, bản gộp: A 2,76 (1,67 tới 3,86); C 0,09 (−0,87 tới 1,06). Sau 2008 cách C ra −1,08 (−1,49 tới −0,67). Vì vậy không ghi mức độ.
- Điều kiện kia (hệ số bằng 0 hoặc âm ở hai trong ba cách) không xảy ra: cả ba đều dương ở bản gộp.
- f19 và f21 thấy Fed có phản ứng, nhưng đều của Fed, nên không kéo bậc lên lại. Lời Fed (f02, f09) là ý định, không phải phép đo. f22 không thấy rõ cách phản ứng đã đổi, trái với f19.
- Hiện nay **đúng**: Fed tăng ngày 16/9 và 9/12/2026, lần sau nêu rõ lạm phát còn cao (f01, f02, f03). Mẫu chỉ có hai lần tăng, và lần giữ nguyên 28/10 nằm giữa. "Đúng" ở đây chỉ nói quan sát mới khớp hướng, không nói hướng đã được chứng minh.

## Thẻ 4, quan hệ 2: thất nghiệp → lãi suất Fed

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình thống kê cố tách nguyên nhân | Như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng | Một bậc: qua phép dịch vòng đã ghi trước, bản gộp, cả A và C | Không |
| Ra bậc | **vừa** | **thấp** |

- Mức độ: cách chính A, bản gộp, −2,05, sai số 95% từ −3,37 tới −0,73 (`4A_that_nghiep_gop`). Bản gộp bỏ các quý lãi suất sát 0.
- **Điểm yếu, đều có trong thân thẻ:** A chỉ sát mép vùng ăn may (−2,05 so với −1,92); trước 2008 thì A nằm trong vùng đó; B từ 2016 ra +0,83 (−1,73 tới 3,39; `4B_that_nghiep_sau`, n = 34).
- f20 cho khoảng −1,5, nhưng là số của Kahn và Palmer dẫn lại trong bài khác; chưa mở bài gốc, không cộng, không đưa vào thân thẻ.
- f56 (IMF) là nhận định, không phải phép đo, không cộng.
- Độ trễ: nửa đường 6,2 quý, sai số 4,2 tới 11,0 (`4A_nua_duong_gop`); từ 2016 là 3,8 quý.
- Hiện nay **đang xét**: tháng 11/2026 thất nghiệp 4,0% còn việc làm giảm 6.000 (f55); Fed tăng vì lạm phát, nên không tách được phần việc làm.

## Thẻ 5: lãi suất Mỹ so với nước khác → USD

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Cú bất ngờ quanh ngày họp Fed (E): cố tách nguyên nhân. Theo tháng (M): chỉ là đi cùng | Như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng, trừ | Cộng một bậc: hai phép thử phải ra số không đều qua | Không cộng: chỉ đúng cho tin bất ngờ từ Fed, trong một ngày |
| Ra bậc | **vừa** | **thấp** |

- Mức độ: E là 4,43, sai số 95% từ 2,99 tới 5,88, n = 166 (`5E_chinh`). Cách chống số lạ cho 3,88 (`5E3_huber`).
- Hai phép thử: USD trước ngày họp, p = 0,76 (`5_gia_truoc_hop`); chênh lệch tháng sau, p = 0,30 (`5_gia_thang_sau`).
- **Ngày thường yếu hơn nhiều.** Phép đã ghi trước ra 0,14 (`5_ngay_thuong`), bản đầu của thẻ đã bỏ sót. Phép khung khớp, thêm sau khi có người soát: 0,69 (0,03 tới 1,35) và 1,07 (0,41 tới 1,72), so với 4,75 và 4,41 ở ngày họp (`5P_khung_khop_*`). Vậy lệch khung giờ chỉ giải thích một phần nhỏ.
- Không chấm "có sự kiện để so" (khởi điểm vừa, trần cao), vì không có nhóm không bị ảnh hưởng.
- f30 và f31 (3,4 và 6,7) đo với tiền các nước giàu, dùng chung nhiều ngày họp và số của Fed: không cộng thêm bậc. f33 và f34 chỉ là đi cùng; bài gốc nói không dùng để suy ra nguyên nhân.
- Ngược lại: 2015–2021 tính theo tháng gần 0 (`5M_2015_2021`); 4–11/4/2025 đi ngược, trọn tháng 4/2025 chênh lệch đứng yên mà USD giảm 3,0% (f37, `5K_4_2025_usd`); lãi suất giải thích được ít (f32, f35, f36).
- Hiện nay **đang xét**: theo tháng 2025–2026 ra 2,94, sai số −1,22 tới 7,11 (`5M_2025_2026`). Từ 15/9 tới 10/12/2026 cùng chiều, nhưng chênh lệch chỉ giải thích khoảng một phần năm (`5P_tu_9_2026_5M` so với `5P_usd_15_9_toi_10_12_2026`).
- f46 nói về lợi suất trái phiếu của Pháp, không phải USD: đã bỏ khỏi thẻ. f51 và f52 mới thấy ở kết quả tìm kiếm, không cộng gì.

## Hai thẻ dùng chung số liệu

Cả hai dùng số của Fed: lãi suất Fed ở thẻ 4, lợi suất 2 năm (phần lớn do Fed kéo) ở thẻ 5; nhiều bằng chứng cũng cùng một nguồn là Fed. Thẻ này đúng **không** làm thẻ kia chắc hơn, và không thẻ nào được nâng bậc nhờ thẻ kia.

## Giới hạn chung

- Số quý của Mỹ là bản đã sửa về sau, không phải số Fed thấy lúc họp.
- Chỉ có lợi suất 2 năm của khu vực euro theo ngày; nó không đại diện cho mọi đồng tiền trong chỉ số rộng.
- Phần lớn bằng chứng là của Fed hoặc người trong Fed. Thẻ 4 gần như chỉ dựa vào Fed; nguồn ngoài chỉ có một nhận định của IMF và báo Thanh Niên. Thẻ 5 có thêm IMF và Bộ Tài chính Mỹ.
- Số tháng 11/2026 (f53, f54, f55) đọc qua báo Thanh Niên; chưa mở được bản gốc của BEA, BLS. DBnomics mới có tới tháng 10, API của BLS hết lượt.
