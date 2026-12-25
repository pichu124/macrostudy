# Kế hoạch 2: kho nghiên cứu đợt 1

**Mục tiêu:** xong 12 thẻ còn lại, 5 bài chuyên đề, 3 trang nước của đợt 1 (mục 7 bản thiết kế).
**Chủ app đã giao ngày 25/12/2026:** làm hết, không dừng chờ duyệt kế hoạch. Mỗi việc có một người soát riêng.
**Bản thiết kế:** `docs/superpowers/specs/2026-12-24-macrostudy-design.md`, mục 4.1–4.4, 6, 7, 8.
**Khuôn mẫu:** thẻ 2 (`vn-gia-xang`) và thẻ 3 (`vn-cpi`).

## Luật chung

- Mỗi con số có nguồn đã mở hoặc phép tính chạy lại được. Không gõ số từ trí nhớ.
- Cách đo ghi và lấy mã SHA-256 trước khi chạy phép ước lượng đầu tiên. Làm khác đi thì ghi thêm ở tệp riêng.
- Độ tin cậy theo mục 4.3. Không đủ dữ liệu thì thẻ chỉ nêu hướng, để trống mức độ.
- Đề xuất, tin báo và luật đã ký luôn tách riêng.
- Repo công khai: chỉ đưa lên bài, trích đoạn dưới 40 từ kèm địa chỉ, mã tính, số của nguồn công khai. Không đưa văn bản tải về, câu trả lời của kết nối, giá Finhay hay SSI, thông tin riêng của chủ app.
- Không khuyên mua bán.

## Mã thẻ

| # | Mã | # | Mã |
|---|---|---|---|
| 1 | `gia-brent` | 8 | `vn-ls-cho-vay` |
| 2 | `vn-gia-xang` (xong) | 9 | `vn-xuat-khau-my` |
| 3 | `vn-cpi` (xong) | 10 | `vn-index-dinh-gia` |
| 4 | `us-lai-suat-fed` | 11 | `vn-no-xau` |
| 5 | `suc-manh-usd` | 12 | `vn-bds-nha-o` |
| 6 | `usd-vnd` | 13 | `vn-chi-tieu-dich-vu` |
| 7 | `vn-ls-tien-gui` | 14 | `mam-non-tu` |

## Các việc

Mỗi việc: viết, chạy bộ kiểm tự động, người khác mở lại nguồn và tính lại, sửa, rồi mới nhận.

- [x] **Việc 1.** Đưa thẻ 2, thẻ 3, bài giá cả và bộ kiểm vào `docs/research/`.
- [ ] **Việc 2.** Đợt A: thẻ 1; thẻ 4 và 5; thẻ 7 và 8; thẻ 13 và 14.
- [ ] **Việc 3.** Đợt B, dùng kết quả đợt A: thẻ 6; thẻ 9; thẻ 10; thẻ 11 và 12.
- [ ] **Việc 4.** Soát chéo 14 thẻ: số trùng nhau, chuỗi tác động khớp, không thẻ nào nói ngược thẻ khác mà không giải thích.
- [ ] **Việc 5.** Bốn bài còn lại (tiền tệ và tỷ giá; thương mại Mỹ–Việt; lạm phát Mỹ, Fed và đồng USD; hộ gia đình và mầm non). Chỉ dùng thẻ đã nhận. Bài giá cả đã có.
- [ ] **Việc 6.** Ba trang nước: Trung Quốc, khu vực đồng euro, Nhật Bản.
- [ ] **Việc 7.** Cập nhật trang riêng tư của chủ app sau mỗi đợt.

## Khi nào nhận một thẻ

1. Bộ kiểm in `LỖI: []`.
2. Người soát mở lại mọi nguồn được tính vào độ tin cậy; không biết trước bậc tin cậy người viết đã gán; tự chấm bậc.
3. Ít nhất 95% trích dẫn đúng ngay lần đầu; trích dẫn sai đã sửa hoặc bỏ. Dưới mức đó thì soát lại lần nữa sau khi sửa.
4. Mỗi con số chính được tính lại bằng mã khác.
5. Người không học kinh tế đọc hiểu.

## Chỗ dễ hỏng

- Số đi cùng nhau bị kể thành nguyên nhân: chỉ được bậc rất thấp tới thấp.
- Chuỗi số Việt Nam ngắn, đổi cách tính, hoặc chỉ có qua báo: nói rõ, để trống mức độ.
- Lãi suất niêm yết khác lãi suất thật khách được hưởng.
- Nguồn bị chặn: ghi `chi_thay_tom_tat`, không tính vào độ tin cậy.
- Hai thẻ dùng cùng một nguồn: không tính là hai bằng chứng độc lập.
