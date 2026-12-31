# Những chỗ làm khác phuong-phap.md

Ghi lúc 2026-12-25T01:19:22Z (giờ quốc tế). Tệp gốc `phuong-phap.md` viết xong lúc 2026-12-25T01:02:29Z, mã SHA-256 `c449daf377a031d80f22a41e7a7c9757c6eb8b3412715032a223852165eb537c`, từ đó không sửa một chữ. Mọi chỗ khác dưới đây đều được quyết **sau khi đã thấy ít nhất một phần kết quả**, nên phải đọc với sự dè dặt đó. Con số theo đúng tệp gốc vẫn nằm trong `ket-qua.json`.

## A. Hai chỗ làm đổi con số

1. **Chuỗi xăng dầu F: bản mã đầu làm sai câu đã ghi.** Tệp gốc nói ghép xăng dầu từ xăng và diesel "theo tỷ lệ ước ở những tháng có đủ ba số" của Cục Thống kê. Bản mã đầu lại lấy tỷ lệ ước từ giá trần (xăng 0,82; diesel 0,16). Kiểm với số so cùng kỳ mà Cục Thống kê nêu thì thấy lệch 3–9 điểm % từ tháng 3/2026. Làm đúng câu đã ghi thì tỷ lệ là xăng 1,00 và diesel gần 0, lệch còn 0–1,6 điểm.
   - Cách chính 4C: bản mã đầu cho 0,387; bản đúng cho 0,370 điểm % CPI cho mỗi +10% xăng dầu. Bản đầu vẫn giữ ở `4C_vung_ban_ma_dau`.
   - Thêm một bản nữa ngoài kế hoạch: tháng 2–11/2026 suy ngược từ số so cùng kỳ (`F_yoy`). Dùng để kiểm, không thay bản chính.
2. **Năm 2026 (Q5): thêm cách tính kiểu Cục Thống kê và lấy nó làm số chính.** Tệp gốc cộng quyền số × F của 12 tháng. Cách đó cộng thẳng các số phần trăm, nên sai khi giá tăng 28% rồi giảm 20%: mười hai số cộng lại không bằng mức đổi thật. Cách của Cục Thống kê là quyền số × % so cùng kỳ, cộng đủ 11 nhóm thì khớp CPI thật trong 0,00–0,11 điểm. Cả hai cách đều được ghi: `5_*_truc_tiep_*` (kiểu Cục Thống kê) và `5_*_cong_thang_*` (đúng tệp gốc). Chênh nhau nhiều nhất ở đoạn giảm: 0,91 so với 0,63 điểm, ở quyền số 4,53.

## B. Phép thử thêm, không thay phép nào

3. Công thức giá chạy với **giá xăng thành phẩm thật** của kỳ 7/3/2026 (`1A_*_kiem_7thang3`). Lúc viết tệp gốc tôi tưởng không có số nào như vậy.
4. **Phép thử giả sạch hơn cho Brent** (`1B_*_gia_sach_*`). Phép thử theo tuần đã ghi trước bị lẫn biến động trong cùng tuần. Bản mới chỉ dùng Brent sau ngày công bố giá. Hai phép thử giả đều được báo.
5. Đường theo tuần **riêng thời kỳ điều hành hằng tuần** (12/2023–12/2025), vì đường chung trộn ba nhịp 15, 10 và 7 ngày.
6. So lên và xuống **ngay trong kỳ**, bên cạnh so tổng.
7. Mức nhỏ nhất phát hiện được cho vòng hai; đoán ngoài mẫu CPI từng tháng 2026.

## C. Chi tiết phải chọn khi viết mã

8. **1/1/2019 bị xếp nhầm** là kỳ chỉ đổi thuế. Thuế tăng nhưng giá giảm, vì giá thế giới vừa giảm mạnh. Kỳ này không được tính vào phép thử "chỉ đổi thuế", mà tính ở 3D.
9. 1/7/2026 không có trong bảng giá từng kỳ. Lấy mức tăng từ bằng chứng x48 (chỉ thấy tóm tắt), đối chiếu với bảng giá đã mở của LuatVietnam, khớp trong 10 đồng.
10. Brent tháng 12/2026 để quy ra % là giá kỳ hạn của Finhay, chỉ đọc trong bộ nhớ. Không ghi mức giá; các số quy đổi được làm tròn và gắn nhãn `dung_finhay`.
11. Lưới tuần và cửa sổ giá bỏ các kỳ chỉ đổi thuế lúc 0 giờ. Chiếu cục bộ theo tuần chỉ chạy ở 0, 1, 2, 3, 4, 6, 8, 12 tuần; theo tháng ở 0, 1, 2, 3, 6, 9, 12 tháng.
12. Hồi quy tháng 1E có thêm biến thuế tính sẵn. Biến công cụ 4F dùng Brent trễ 0–5 tháng và thuế trễ 0–3 tháng.
13. Ở 4E, "cùng tháng ở năm khác" chỉ lấy năm có Tết rơi gần giống, và phải còn từ 3 năm trở lên.
14. Khoản giá không nằm trong giá tính thuế tiêu thụ đặc biệt (khoảng 1.500–1.700 đồng/lít) là **tự suy** từ hai lần đổi thuế 2026, chưa có văn bản xác nhận. Nó chỉ dùng cho mốc 1/4/2027.
15. Quy phần 1/1/2027 ra CPI: xăng dầu đổi = 0,95 × % của E10, theo tỷ lệ của rổ mới (2–11/2026), không theo tỷ lệ chung.

## D. Sửa sau ba lượt soát độc lập

Ghi lúc 2026-12-25T02:05:05Z (giờ quốc tế). Mọi thay đổi dưới đây làm **sau khi đã thấy kết quả**. Bản cũ của `ket-qua.json` và của mã nằm trong `ban-truoc-sua/`; so hai bản bằng `ma/so_hai_ban.py`.

16. **Thuế nhập khẩu tối đa** (`3A_*_nhap_khau_toi_da`) đổi cách lấy giá thế giới. Cách cũ lấy giá bán trừ chi phí, mà phần chi phí đó đã lẫn thuế nhập khẩu của năm 2025, nên ra thấp với xăng. Cách mới lấy giá thành phẩm in trong thông báo 24/12/2026, đổi ra đồng bằng tỷ giá tháng 11/2026 của bộ số. E10 từ 1.533 lên 1.599 đồng, E5 từ 1.438 lên 1.627, diesel từ 1.568 xuống 1.530. Kéo theo `3A_2027_*_het_han_cong_nhap_khau_toi_da` và `5_2027_het_han_cong_nhap_khau_toi_da` (1,70 thành 1,71 điểm). Vẫn chưa kể cước và phụ phí. Số cũ giữ ở trường `cach_cu`.
17. **Phần giá không chịu thuế tiêu thụ đặc biệt**: thêm số của chính Bộ Công Thương cho E10 kỳ 1/11/2026, 1.658 đồng. Câu "chưa có văn bản xác nhận" ở mục 14 từ nay chỉ còn đúng cho kỳ 1/7/2026.
18. **Kỳ 1/11/2026 theo số Bộ** (`3B_2026-11-01_*_theo_so_bo`): mức giá giảm chia cho phần thuế Bộ nêu ra đúng 1,00. Cùng một cơ quan tính cả hai, nên chỉ xác nhận công thức, không thay tỷ lệ 0,94 đã tính theo cách ghi trước.
19. **Độ trễ**: chạy lại đường theo tuần với 4, 8, 10, 12 độ trễ (`1D_*_nhip7_cat*`). Mốc 90% đều rơi vào tuần 1. Mốc tuần 6 của E5 và RON95 chỉ có khi cắt đúng ở 6. Vì vậy 0–6 tuần trong thẻ là khoảng an toàn, không phải số đo.
20. **Khoảng của Brent trong thẻ** bỏ cách 1E, vì 1E không quy về điều kiện 2025 được. Khoảng từ 5,1–8,3 thành 5,1–7,5. Số 1E vẫn nằm trong `ket-qua.json`.
21. **Nếu thuế tháng 5/2026 vẫn như đầu năm** (`5_thue_cu_*`, `5_tang_them_neu_giu_thue`): phép tính giả định, giữ nguyên giá thế giới, quỹ và thuế nhập khẩu, theo kiểu Cục Thống kê như mọi số `5_*_truc_tiep_*`. Thêm `5_tang_phan_con_lai` để bốn dòng trong bài cộng đủ.
22. Ngoài các mục trên, không con số nào đổi.

## E. Hoàn tất lượt sửa

Ghi lúc 2026-12-25T03:52:31Z (giờ quốc tế).

23. Thêm một dòng `4C_8_2020_12_2025_thang0`. Con số này đã có sẵn trong trường phụ của `4C_vung_8_2020_12_2025`; nay ghi riêng, kèm khoảng 95%, để ai bấm vào mã dẫn trong thẻ thấy đúng số. Vài mục khác được thêm hoặc sửa lời giải thích ở `ghi_chu`, trong đó có kỳ 1/7/2026 ở mục 9: thông báo gốc nay đã mở (x53), khớp từng đồng. Không con số nào đổi.
24. Bốn mục bằng chứng (c05, c09, c12, x66) sửa lời khẳng định hoặc lời hạn chế. Đoạn trích giữ nguyên.
25. Lời văn hai thẻ và bài được viết dễ đọc hơn; `cham-diem.md` sửa cho khớp thẻ. Cả lượt sửa chỉ đổi một bậc: hướng của thuế, từ cao xuống vừa.
26. `ma/kiem_the.py` nay soát mọi mục bằng chứng, so bảng bậc với phần khai của thẻ, và cho nêu số làm tròn có dùng giá Finhay trong thân bài nếu đoạn đó ghi tên Finhay.

## F. Lượt sửa cuối

Ghi lúc 2026-12-25T04:21:06Z (giờ quốc tế). Mọi thay đổi dưới đây làm **sau khi đã thấy kết quả**. Bản cũ nằm trong `ban-truoc-sua-2/`.

27. **Mốc tháng 12/2025 của xăng dầu** (`5_xang_dau_yoy_12_2025`) đổi cách tính. Cục Thống kê không nêu số so cùng kỳ của tháng này. Cách cũ nhân dồn 12 tháng của chuỗi F, ra −4,26%. Nhưng nhân dồn như vậy cho tháng 1/2026 ra −11,10% trong khi Cục Thống kê nêu −9,62%, tức là chuỗi nhân dồn thấp quá. Cách mới đi lùi đúng một tháng từ số −9,62% đó, ra −2,66%; đi lùi hai tháng từ số của tháng 2 thì ra −2,53%. Số cũ giữ ở trường `cach_cu`. Kéo theo: phần xăng dầu trong đoạn lên từ 1,05–1,39 xuống 1,00–1,31 điểm (47–62% thay cho 50–66%); phần còn lại từ 0,18–0,52 lên 0,26–0,57; bản có gộp vòng hai từ 1,00 xuống 0,95. Các mục `5_ca_nam_*` cũng đổi. Đoạn xuống không đổi.
28. **Nhãn thời kỳ** của các mục 4C, 4D, 4F, 4G, 4V2, `4_nhom_*` và `4_gia_F_*` nay lấy từ tháng đầu và tháng cuối thật sự có trong mẫu. Cách chính bắt đầu từ 8/2018 (100 tháng), không phải 5/2018, vì tháng 4/2018 thiếu số xăng dầu mà mô hình cần ba tháng trước đó. Chỉ sửa nhãn, không con số nào đổi.
29. **Chuỗi F của bản mã đầu** (`4_ban_ma_dau_*`): chuỗi này từng ghép sai so với câu đã ghi trước, và được sửa sau khi đã thấy kết quả. Nay chạy lại các phép thử với bản đầu: xăng dầu tháng sau p = 0,50; giáo dục p = 0,14; viễn thông p = 0,51; giao thông 4,30%; cộng ba tháng 0,39 [0,19–0,58]. Cả hai bản đều qua.
30. **Giá 24/12/2026 nếu thuế vẫn như đầu năm** (`3A_*_neu_thue_dau_2026`): thêm mới, phép tính giả định, chưa kể thuế nhập khẩu. E5 ra khoảng 22.930 đồng, giá thật 17.900.
31. **Hướng của tỷ giá** hạ từ thấp xuống rất thấp: x58 là lời của Bộ Công Thương, cũng là nơi ra bộ số giá, nên không phải nguồn độc lập. Áp đúng tiêu chuẩn đã dùng cho thuế.
32. **Bằng chứng**: thêm x69–x71, c75–c78. Sửa lời ở x55, x62, c05, c06, c67. Đổi địa chỉ của c66, c67 sang trang web, vì đoạn trích lấy từ đó chứ không có trong tệp PDF. Không đoạn trích cũ nào đổi. Mã sửa: `ma/sua_bang_chung_2.py`.
33. Thêm lời giải thích ở `5_giam_thang11_truc_tiep_w453` và `5_tang_truc_tiep_w453`: so với mức góp của cả nhóm giao thông.

## G. Sau Nghị quyết 54/2026/NQ-CP

Ghi ngày 31/12/2026, **sau khi đã thấy** giá mới.

34. Thêm x72–x77 và các mục `3B_2027-01-01_*`, `3A_2027_04_*`, tính bằng `tinh/them_2026_12_31.py`. Không con số cũ nào đổi; các mục `3A_2027_*` ghi ngày 25/12 giữ nguyên để so với thực tế.
35. `3A_2027_04_e10` lấy giá trước thuế chiều 31/12, phần không chịu thuế tiêu thụ đặc biệt vẫn là 1.658 đồng như Bộ nêu cho kỳ 1/11/2026.
