# Ghi thêm: những gì làm khác hoặc làm sau khi thấy kết quả

`phuong-phap.md` không đổi từ lúc lấy SHA-256 (25/12/2026, 09:57 UTC). Mã `T_` (tệp `tinh/7_them.py`) là phép nghĩ ra **sau** khi thấy kết quả, không dùng để nâng bậc. Mã `F_` lấy qua Finhay, chỉ để kể.

## Làm khác bản ghi trước
1. **Bài lệch phần chênh.** Bản ghi trước nói mở từng bài đọc bằng mắt. Thực tế: 52 bài lệch trên 2 triệu đồng/lượng so với phần chênh báo nêu bị **bỏ luôn**, vì đa số do máy đọc nhầm số báo nêu. Tháng dùng trung vị nên một bài sai ít ảnh hưởng.
2. **Soi mẫu 26 bài bằng mắt:** khoảng 24 bài đúng; sai còn lại ở bài cũ (2012, 2016).
3. **Tải thêm bài giá USD** cho tháng có dưới hai bài. Chọn theo tháng thiếu, không theo giá trị. USD tự do chỉ liền mạch từ 1/2018; trước đó thưa. Các tháng 7, 11 và 12/2026 chỉ có **một** bài ghi giá tự do.
4. **Hai đợt 2024 chồng nhau.** Cửa sổ ba tháng của đợt đấu thầu tháng 4 chứa luôn đợt bán thẳng tháng 6, nên −16,0 (`Q1_dau_thau_2024_3t`) không phải công của đấu thầu. Trong tháng 4–5/2024 báo ghi chênh lệch còn rộng ra (g22).
5. **Giá nhẫn** thiếu trước 2019, nên bỏ các mục nhẫn của đợt 2012, 2013.

## Phép thêm sau
6. **Quan hệ giá thế giới, giá độc lập** (`T_2_gia_doc_lap`): thay giá thế giới trong báo bằng bình quân tháng của nguồn khác. Vẫn −0,27. Lý do làm: giá thế giới nằm ở mẫu số của phần chênh, sai số của nó tự sinh ra dấu trừ.
7. **Riêng tháng này, theo giai đoạn** (`T_2A_ngay_…`): trừ ở cả ba giai đoạn. Tổng hai tháng thì giai đoạn cuối gần 0 (`2A_6_2024_2026`).
8. **Bỏ từng năm cho quan hệ vàng → USD tự do** (`T_3A_bo_nam_…`): 0,09 tới 0,12.
9. **Thêm giá ngân hàng** (`T_3A_co_gia_nh`): hai phần chênh cùng chia cho giá USD ngân hàng nên có thể cùng lên xuống giả tạo. Thêm vào vẫn 0,11.
10. **Đếm tháng trái ý:** 21 trong 54 tháng vàng chênh từ 10% mà USD tự do chênh dưới 1% (`T_trong_do_U_duoi_1`).
11. **Đếm 7–12/2026:** `T_Q2_so_thang_nguoc_2026`, `T_Q3_so_thang_cung_2026`.
12. **Ngày 24/12/2026:** tỷ giá 26.230 suy từ giá 25/12 (26.150, giảm 80 đồng).

## Mức độ của quan hệ vàng → USD tự do
Luật ghi trước cho ghi (sai số không chứa 0, cùng dấu ba giai đoạn). Khoảng 0,05–0,13 là số của **ba giai đoạn khác nhau**, không phải ba cách tính trên cùng dữ liệu. Giai đoạn cuối có sai số vừa chạm 0, nên bậc mức độ chỉ là rất thấp.

## Phép kiểm suýt hỏng
Quan hệ giá thế giới: giá tháng SAU cho p = 0,0504 (`2_thu_thang_sau`), ngưỡng hỏng là 0,05. Qua sát nút, nên không nâng bậc. (Số trước khi sửa dữ liệu; tính lại thì hỏng, xem cuối tệp.)

## Dùng chung nguồn
Hai thẻ dùng cùng bài báo và cùng giá USD ngân hàng, nên không độc lập. Tỷ giá bù chỗ thiếu lấy từ `kho/tygia`. Gần hết giá lấy từ một tờ báo (Thanh Niên).

## Đợt 6/2024 với USD tự do
Luật ghi trước hỏi phần chênh USD có hẹp lại không: có, −0,6 (`3F_U_dot_6_2024_3t`). Xem kỹ thì phần hẹp nằm trước đợt bán: 3/2024 là 3,0, tháng 5 đã còn 1,3 (`U_2024-05`), ba tháng sau vẫn 1,3 (`T_U_ba_thang_sau_6_2024`). Vì vậy không tính đây là bằng chứng ủng hộ và không nâng bậc.

## Sau khi có người soát (25/12/2026)

- Máy đọc nhầm giá mua thành giá bán ở khoảng 290 bài báo cũ (phần lớn 2011–2019). Đã sửa `tinh/4_trich.py` và tính lại tất cả. Tháng 5/2024 từ 25,9% xuống 24,1%.
- Sau khi sửa, phép thử giá tháng sau có sai số 95% không chứa 0 (`2_thu_thang_sau`), tức phép đo quan hệ giá thế giới hỏng theo luật ghi trước. Hướng hạ còn rất thấp, hiện nay đang xét.
- Thẻ 17: bỏ mức độ của quan hệ vàng.
- Một số bằng chứng sửa thẳng trong `bang-chung.json` (g02, g11, thêm g63), không qua `8_bang_chung.py`.
