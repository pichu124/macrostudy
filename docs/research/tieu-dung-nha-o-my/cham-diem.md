# Chấm độ tin cậy: thẻ 22 và thẻ 23 (25/12/2026)

Mã d ở `bang-chung.json`, mã khác ở `ket-qua.json`. Chuyện nước Mỹ, bằng chứng nước Mỹ, nên không trừ bậc nước ngoài.

| Thẻ | Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|---|
| 22 | Thu nhập thật (+) | thấp | để trống | đang xét |
| 22 | Thuế quan đẩy giá (−) | vừa | thấp | đang xét |
| 22 | Tài sản, tiền để dành (+) | rất thấp | để trống | đang xét |
| 23 | Lãi suất vay mua nhà (−) | vừa | để trống | đang xét |
| 23 | Khóa lãi vay (−) | vừa | để trống | đúng |

## Thẻ 22: thu nhập thật (+)

| | |
|---|---|
| Loại bằng chứng | So vùng nợ nhiều với vùng nợ ít (d01, d02); hỏi giả định (d03); hai số đi cùng (A1, A3, A4) |
| Khởi điểm, trần | vừa, cao |
| Cộng | A1 ghi trước, đạt; chi y tế gần 0. Đáng cộng một |
| Trừ | A2 từ 2010 chỉ 0,02 [−0,16 tới 0,21], bỏ quãng đổi thuế vẫn vậy; d01 đo tiền trả nợ, không đo lương hay việc làm. Trừ một |
| Bậc | hướng **vừa**; mức độ **để trống** vì A1 (0,40) và A2 (0,02) vênh quá xa |
| Hiện nay | thu nhập trừ trợ cấp +0,8%, tiêu dùng +2,5%: chưa tách được, đang xét |

## Thẻ 22: thuế quan đẩy giá (−)

| | |
|---|---|
| Loại bằng chứng | So nhóm hàng chịu thuế nhiều và ít (d07–d10), giá (d11); mô hình IMF (d19) |
| Khởi điểm, trần | vừa, cao |
| Cộng | không: B1_gia đạt, phép thử giả giá qua, nhưng chỉ nói về giá |
| Trừ | không trừ hướng. Mức độ hạ một: một nghiên cứu, dữ liệu tư nhân; B1_luong không thấy giảm và phép thử giả hỏng |
| Bậc | hướng **vừa**, mức độ **thấp** |
| Hiện nay | giá có lên, nhưng tổng lượng hàng vẫn tăng 5,2% từ 1/2025 (B2_luong_*): không tách được, đang xét |

## Thẻ 22: tài sản, tiền để dành (+)

| | |
|---|---|
| Loại bằng chứng | Hai số đi cùng cả nước (d14); nhận định (d23) |
| Khởi điểm, trần | rất thấp, thấp |
| Cộng | không |
| Trừ | bằng chứng ngược có so vùng: d12 |
| Bậc | hướng **rất thấp**, mức độ **để trống** |

## Thẻ 23: lãi suất vay mua nhà (−)

| | |
|---|---|
| Loại bằng chứng | Mô hình theo thời gian (N1–N5); nghiên cứu lãi đổi bất ngờ (d40); nhận định Fed, IMF (d32, d33, d38) |
| Khởi điểm, trần | thấp, vừa |
| Cộng | một: phép ghi trước đạt, chi y tế gần 0, nguồn độc lập d40 cùng chiều |
| Trừ | không trừ thêm, vì đã chạm trần. Điểm yếu: N7 sát mức hỏng, N9 chứa 0, chung cư ngược chiều, ba trong sáu đợt đã xong không giảm (1999, 2013, 2023) |
| Bậc | hướng **vừa**; mức độ **thấp**: sai số từ −13,0 tới −0,2 |
| Hiện nay | lãi lên 0,9 điểm, xây nhà riêng lẻ −5,0%; doanh nghiệp nêu thẳng lãi vay (d30): đúng. Tồn nhà mới cũng góp phần (d35) |

## Thẻ 23: khóa lãi vay (−)

| | |
|---|---|
| Loại bằng chứng | So người vay lãi thấp với người vay lãi cao (d36, d37) |
| Khởi điểm, trần | vừa, cao |
| Cộng | không: d38, d39 chỉ nhắc lại, không phải phép đo mới |
| Trừ | không trừ hướng; một nghiên cứu, một đợt, nên không ghi mức độ. Tỷ phần 44% đổi nhiều theo cách tính (phụ lục của bài) |
| Bậc | hướng **vừa**, mức độ **để trống** |
| Hiện nay | d31, d34: đúng |

## Sau khi có người soát (25/12/2026)

- Thẻ 22, thu nhập: hướng hạ từ "vừa" xuống "thấp". Thu nhập của bốn quý sau cũng "đoán" được tiêu dùng (`S_A1_thu_nhap_quy_sau`), nên phép đo chính chỉ cho thấy hai số đi cùng nhau.
- Thẻ 22, thuế quan: thêm bằng chứng ngược 2018–2019 (d51); giữ bậc.
- Thẻ 23, lãi vay: bỏ mức độ, vì đổi nhẹ cách tính là khoảng sai số chạm 0 (`S_N1_them_quy_nay`, `S_N1_them_nhip_xay`). Hiện nay đổi sang "đang xét".
