# Chấm độ tin cậy cho hai thẻ mẫu

Chấm ngày 25/12/2026, theo mục 4.3 của bản thiết kế; sửa cùng ngày sau các lượt soát độc lập. Hướng và mức độ chấm riêng. Hai bậc bị hạ: hướng của thuế từ "cao" xuống "vừa", hướng của tỷ giá từ "thấp" xuống "rất thấp".

- Mã kết quả (như `1B_e5_pct_2025`) nằm trong `ket-qua.json`.
- Mọi mã bằng chứng (x01–x71, c01–c78) nằm trong `bang-chung.json`.

## Bảng kết quả

| Thẻ | Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|---|
| 2 | Brent → giá xăng dầu | vừa | thấp | đúng |
| 2 | USD/VND → giá xăng dầu | rất thấp | rất thấp, để trống con số | đang xét |
| 2 | Thuế → giá xăng dầu | vừa | vừa | đúng |
| 3 | Giá xăng dầu → CPI | vừa | thấp | đúng |

## Luật đã dùng

1. **Khởi điểm và trần** theo loại bằng chứng: có sự kiện để so nơi bị ảnh hưởng với nơi không bị: vừa, trần cao. Mô hình thống kê cố tách nguyên nhân: thấp, trần vừa. Chỉ thấy cùng lên cùng xuống: rất thấp, trần thấp.
2. **Nước ngoài** trừ một bậc.
3. **Lên bậc** cần nguồn độc lập mới, hoặc phép thử đã ghi rõ trước khi xem kết quả. Mỗi quý tối đa một bậc, nên lần chấm đầu này mỗi ô cũng vậy. Muốn "cao" thì cần thêm ba lần biến động lớn riêng rẽ.
4. **Xuống bậc ngay** khi nguồn sai hoặc phép thử cho hướng ngược lại.
5. Chỉ bằng chứng **đã mở nguồn** được tính. Loại "chỉ thấy tóm tắt" không cộng gì.
6. Nhiều bài dẫn một nguồn chỉ tính một.

Bản thiết kế không định nghĩa "hiện nay". Ở đây hiểu là: **đúng** khi có quan sát từ 6/2026 trở đi khớp hướng; **đang xét** khi không kiểm được bằng số liệu; **gãy** khi quan sát mới đi ngược.

## Bộ số giá bán lẻ có tin được không

Câu này phải trả lời trước, vì 284 trên 337 dòng của `gia_ban_le_tung_ky.csv` được đọc từ kết quả tìm kiếm, chưa mở trang gốc.

- Người gom số đã so với câu của Cục Thống kê (nguồn đã mở): E5 khớp trong 10 đồng ở 41 trên 44 phép so.
- Tôi mở 12 thông báo gốc từ 12/2022 tới 12/2026 và so từng mức giá (`ma/kiem_ky_mo.py`): **33 trên 34 mức khớp từng đồng**, một mức lệch 3 đồng (E5 ngày 29/10/2026, do trước đó phải suy ra). Sáu mức nữa trong các thông báo đó chưa có trong bộ số.
- Kết luận: dùng được để tính. Nhưng 12 thông báo không phải mẫu ngẫu nhiên, và phần lớn các kỳ chưa mở. Đây là một lý do giữ mức độ của Brent ở bậc thấp.

---

## Quan hệ 1: Brent → giá xăng dầu bán lẻ

**Loại bằng chứng.** Hồi quy 262 kỳ điều hành trên giá đã trừ thuế (`1B_*`), bốn cách khác, và các phép thử giả. Đây là mô hình cố tách nguyên nhân. Không có nhóm "không bị ảnh hưởng" để so.

### Hướng: vừa
1. Khởi điểm: thấp. Trần: vừa.
2. Phép thử ghi trước (`phuong-phap.md`, mục 10) đều qua:
   - Giá trước thuế không đi ngược Brent ở đợt nào trong 10–11 đợt Brent đổi từ 20% (`1C_e5_dot1` tới `1C_e5_dot11`).
   - Khoảng 95% không chứa 0 (`1B_e5_tong` 0,96 [0,84–1,08]).
   - Đoán năm 2026 tốt hơn câu "giá không đổi" (sai số bằng 0,70 lần với E5).
   → lên một bậc: vừa.
3. Nguồn trong nước đã mở cùng chiều: x04, x08, x09, x35, x60. Đã lên một bậc và đã chạm trần, nên không cộng nữa.
4. Nước ngoài (x41, x42) trừ một bậc: không làm đổi kết quả.
5. Bằng chứng ngược (x43, x45) nói về thời Nhà nước giữ giá hoặc về nước khác: không hạ bậc, nhưng ghi vào "gãy khi". Ba mục x19, x39, x40 mới chỉ thấy tóm tắt nên không cộng cũng không trừ; thẻ kể ở "Nghiên cứu nói khác".
6. Vết gợn phải nêu: Brent 14 ngày *sau* vẫn hơi "giải thích" giá hôm nay (`1B_e5_gia_sach_14ngay` 0,08, dưới ngưỡng hỏng đã ghi trước). **Chốt: vừa.**

### Mức độ: thấp
1. Khởi điểm: thấp. Trần: vừa.
2. Có lên không? Phép đoán năm 2026 qua ngưỡng, nhưng đoán thiếu nhiều: E5 đoán cộng dồn 5.865 đồng, thật 7.736; diesel đoán 6.366, thật 11.889.
3. Bốn cách tính quy được về giá và thuế năm 2025 cho từ 5,1% tới 7,5%; đây là khoảng ghi trong thẻ. Cách thứ năm (`1E_xang_pct`, 8,3%) dùng ít tháng hơn và không quy về năm 2025 được, nên để ngoài. Kể cả nó thì cách lớn nhất gấp 1,6 lần cách nhỏ nhất.
   - Sai số 95% của cách chính: E5 5,7–7,3% (`1B_e5_pct_2025`), diesel 5,6–8,0% (`1B_diesel_pct_2025`).
   - Ở giá và thuế tháng 12/2026: E5 7,9%, diesel 6,3% (`1B_e5_pct_12/2026`, `1B_diesel_pct_12/2026`).
4. Diesel không ổn định: riêng 2026 hệ số là 2,24 (`1B_diesel_vung_2026`) so với 1,02 của các năm trước (`1B_diesel_tong`).
5. Không đủ lý do để lên. **Chốt: thấp.** Nếu chỉ xét xăng ở điều kiện 2025 thì có thể lập luận cho bậc vừa; tôi chấm cả quan hệ nên lấy bậc thấp hơn.

### Hiện nay: đúng
Brent theo ngày chỉ có tới 8/6/2026, nên không đo được bằng Brent cho cuối năm. Thay vào đó dùng giá xăng thành phẩm trong thông báo gốc: 24/12 thế giới tăng, trong nước tăng (x60); 26/11 thế giới giảm, trong nước giảm ít hơn nhiều vì quỹ thu thêm (x59, x68).

---

## Quan hệ 2: USD/VND → giá xăng dầu bán lẻ

**Loại bằng chứng.** Hồi quy có chạy (`2B_*`), nhưng theo luật tự đặt trước thì **phép đo hỏng**: mức nhỏ nhất nó thấy được là 2,18 với E5, trong khi công thức chỉ cho 0,86. Mô hình không tách được gì thì không được hưởng khởi điểm của mô hình.

### Hướng: rất thấp
1. Khởi điểm: rất thấp. Trần: thấp.
2. Bản đầu cho lên "thấp" nhờ x58 (kỳ 21/12/2022, Bộ Công Thương nói tỷ giá giảm nên giá trong nước giảm). Nay rút lại: Bộ cũng là nơi ra bộ số giá, nên không phải nguồn độc lập, đúng tiêu chuẩn đã dùng cho thuế. x06 chỉ nói cách tính thuế nhập khẩu; x47 là lời một chuyên gia trả lời báo.
3. Không có phép thử nào qua. `2B_e5_chinh` 0,01 [−1,52 đến 1,53] là "không thấy", không phải "không có". `2B_diesel_chinh` 2,08 [0,30 đến 3,85] trông rõ (p = 0,02), nhưng dưới mức nhỏ nhất phép đo thấy chắc (2,54), nên không dùng. **Chốt: rất thấp.**

### Mức độ: rất thấp, để trống
1. Khởi điểm: rất thấp. Không có gì để lên.
2. Bản thiết kế dặn: chưa có dữ liệu tốt thì chỉ nêu hướng. Vì vậy `thap`, `cao` để trống.
3. Phép tính theo công thức (`2A_*`, 0,77–0,88% cho mỗi 1% tỷ giá) được kể trong bài như phép tính theo luật, không phải số đo. **Chốt: rất thấp.**

### Hiện nay: đang xét
Công thức còn hiệu lực, nhưng không có số liệu để kiểm.

---

## Quan hệ 3: Thuế → giá xăng dầu bán lẻ

**Loại bằng chứng.** Bốn lần thuế đổi vào lúc 0 giờ, giữa hai kỳ điều hành, nên giá thế giới trong công thức đứng yên:

| Ngày | Đổi gì | E5 đổi thật | Theo luật | Tỷ lệ | Nguồn gốc đã mở |
|---|---|---|---|---|---|
| 1/1/2023 | thuế môi trường tăng | +1.045 đ | +1.045 đ | 1,00 | x51 |
| 1/7/2025 | thuế giá trị gia tăng 10% → 8% | −381 đ | −380 đ | 1,00 | x52 |
| 1/7/2026 | thu lại thuế tiêu thụ đặc biệt | +1.426 đ | +1.549 đ | 0,92 | x53 |
| 1/11/2026 | bỏ thuế tiêu thụ đặc biệt | −1.804 đ | −1.928 đ | 0,94 | x54, x55 |

Hai lần cuối có nhóm đối chứng: diesel không chịu thuế này và giá diesel không nhúc nhích (x53 cho 1/7, x64 cho 1/11). Quỹ bình ổn cũng không đổi mức (x53, x54, x55).

(`ket-qua.json` ghi mức đổi 1/11 là −1.807 vì giá 29/10 trong bộ số được suy ra là 26.030; bản gốc ghi 26.027. Tỷ lệ không đổi ở hai chữ số.)

### Hướng: vừa
1. Khởi điểm: vừa. Trần: cao.
2. Có lên "cao" không? Bản chấm đầu đã cho lên, ba lượt soát thấy chưa đủ, và tôi đồng ý:
   - Phép thử ghi trước là "sai nếu tỷ lệ truyền dưới 0,5 ở từ hai kỳ chỉ đổi thuế". Nhưng ba trong bốn kỳ đã được tính nhẩm trước khi viết cách đo. Chỉ còn kỳ 1/7/2025 chưa nhẩm, nên phép thử gần như không thể trượt. Kỳ đó đổi chưa tới 2%, không có nhóm đối chứng, và giá thô đã được đọc trước.
   - Bốn nguồn gốc đều từ Bộ Công Thương, cơ quan tự tính giá trần từ thuế. Không có nguồn độc lập.
3. Điều kiện "ba lần biến động lớn riêng rẽ" thì đã có: 1/1/2023 (+5,2%), 1/7/2026 (+7,4%), 1/11/2026 (−6,9%). Còn thiếu một phép thử thật sự ghi trước.
4. Điều được chứng minh là *giá trần* theo thuế, không phải giá thật ở từng cây xăng. **Chốt: vừa.** Xét lên "cao" sau mốc 1/1/2027.
5. **Đã xét ngày 31/12/2026.** Phép thử ghi trước đậu: `3A_2027_*_phuong_an_1` đoán E10 +1.863, diesel +2.235; thật là +1.891 và +2.152 (x75, x76). Tỷ lệ truyền 1,00 (`3B_2027-01-01_e10`, `3B_2027-01-01_diesel`). Quỹ bình ổn trích 0, chi 0 ở cả hai mức giá (x77). Điều còn thiếu là nguồn ngoài Bộ Công Thương, nên **vẫn giữ vừa**.

### Mức độ: vừa
1. Khởi điểm: vừa. Trần: cao.
2. Có lên không? Kỳ 29/10/2026 Bộ công bố phần thuế trong giá E10 là 1.575 đồng, E5 là 1.804 đồng (x55), đúng bằng mức giảm đêm 1/11 (`3B_2026-11-01_e5_theo_so_bo` bằng 1,00). Nghĩa là truyền trọn, còn số 0,94 thấp có lẽ vì phép tính của mình lấy mức thuế hơi lớn. Đây là lời giải thích tìm ra **sau** khi thấy kết quả, và cùng cơ quan. Không tính là nguồn độc lập.
3. Thẻ ghi đủ khoảng 0,79–1,02 của các phép tính chính trong `ket-qua.json`, không tự sửa thành 1,00. Bốn kỳ chỉ đổi thuế cho 0,92–1,00. Hồi quy cho 1,02 (E5), 0,97 (RON95), 0,79 (diesel), nhưng sai số rất rộng: diesel từ −0,76 tới 2,34 (`3D_hoiquy_diesel_chinh`). Các bản có thêm năm 2026 ra từ 0,34 (`3D_hoiquy_diesel_ca2026`) tới 1,39 (`3D_hoiquy_ron95_ca2026`), vì kỳ 26/3 đổi nhiều thứ cùng lúc; thẻ nêu ra nhưng không dùng.
4. Thực chất chỉ có **hai cách tính**: so từng lần đổi thuế (`3B_*`) và gộp mọi kỳ (`3D_*`). Hai số `3C_*` trùng khít `3B_*` vì giá diesel không đổi. Bản thiết kế muốn ít nhất ba cách. Phép tính của Bộ Tài chính, giảm 1.000 đồng thuế thì giá giảm khoảng 1.080 đồng (x34), cùng chiều nhưng là tính trên giấy, không phải số đo, nên không đếm.
5. Thuế nhập khẩu chưa có lần nào đo sạch. **Chốt: vừa.** Đây là bậc khởi điểm; thiếu cách thứ ba nên không lên.

### Hai kỳ bị loại
- **1/1/2019**: thuế tăng nhưng giá giảm, vì trùng lúc giá thế giới giảm mạnh.
- **26/3/2026**: ba thứ đổi cùng lúc: thuế về 0, quỹ ngừng chi 3.000 đồng/lít xăng, giá thế giới giảm hơn 7% (x56, x57). Mức giảm 4.749 đồng của E5 **không** phải tác động của thuế, dù x22 gọi như vậy.

### Hiện nay: đúng
Lần gần nhất là 1/11/2026.

---

## Quan hệ 4: Giá xăng dầu → CPI

**Loại bằng chứng.** Mô hình theo tháng, 100 tháng (`4C_*`, `4D_*`, `4F_*`), cộng phép tính theo quyền số của Cục Thống kê (c01).

### Hướng: vừa
1. Khởi điểm: thấp. Trần: vừa.
2. Phép thử ghi trước đều qua:
   - Xăng dầu tháng sau không "giải thích" CPI tháng này (`4_gia_F_thang_sau_2026-11`, p = 0,61).
   - Nhóm viễn thông không nhúc nhích (`4_nhom_buu_chinh_vien_thong`), nhóm giao thông thì có (`4_nhom_giao_thong`, 4,3%).
   - Cộng ba tháng vẫn trên 0 (`4C_chinh_3thang` 0,37 [0,16–0,58]).
   → lên một bậc: vừa, chạm trần.
   Chuỗi xăng dầu được sửa cho đúng câu đã ghi *sau khi* đã thấy kết quả; bản đầu cũng qua các phép thử này (`4_ban_ma_dau_F_thang_sau`, `4C_vung_ban_ma_dau`).
3. Vết gợn: nhóm giáo dục ngược dấu và sát ngưỡng (`4_nhom_giao_duc`, p = 0,09). Thẻ có nói.
4. Nước ngoài (c50, 72 nước, 0,4 điểm) cùng chiều, trừ một bậc: không đổi kết quả.
5. Nghiên cứu về Việt Nam nói khác (c31, c32) và nói cùng chiều (c73) mới chỉ thấy tóm tắt: không cộng, không trừ. **Chốt: vừa.**

### Mức độ: thấp
1. Khởi điểm: thấp. Trần: vừa.
2. Trong tháng: bảy phép tính cho 0,36–0,45. Khoảng này gộp hai rổ hàng: 0,36 là của rổ cũ tới 10/2025; rổ mới cho 0,39–0,47, mới có 13 tháng (`4B2_tu_11_2025_gia_tran`, `4B2_tu_11_2025_F_yoy`). Nhưng Cục Thống kê vừa là nơi tính CPI, vừa là nơi công bố quyền số, nên các phép này không thật sự độc lập với nhau. 4A và 4B chỉ tính là một.
3. Sai số 95% của cách chính rộng hơn khoảng trên: 0,27–0,51 (`4C_chinh_den_thang0`). Theo thời kỳ cũng không đều: chỉ lấy 8/2020–12/2025 thì còn 0,23 (`4C_8_2020_12_2025_thang0`).
4. Sau ba tháng thì yếu: chỉ tính từ 8/2020 là 0,18 [−0,04 đến 0,39] (`4C_vung_tu_8_2020`); bỏ các năm 2020, 2022, 2026 là 0,12 [−0,29 đến 0,54] (`4C_vung_bo2020_2022_2026`).
5. Đoán từng tháng 2026 lệch khoảng 0,45 điểm mỗi tháng (`5_ngoaimau_rmse`).
6. Con số trong tháng đáng tin hơn con số ba tháng, nhưng luật chấm cả quan hệ. Không đủ lý do để lên. **Chốt: thấp.**

Tỷ trọng xăng dầu 4,53% (c03, c74) chưa xác nhận, nên không dùng để chấm. Nó chỉ dùng cho các mức CPI đầu 2027, và thẻ nói rõ.

### Phần lan sang giá khác (vòng hai): không chấm
Đo được −0,01 [−0,21 đến 0,19] (`4V2_khong_xang_w359_2026-11_tre3`). Phép đo chỉ thấy được từ khoảng 0,29 trở lên, nên câu đúng là "chưa thấy rõ". Không ghi "không có".

Chỉ lấy số từ 2021 thì ra số âm và sát ngưỡng: −0,26 (`4V2_loi_2_2021_12_2025_tre3`, p = 0,051) và −0,22 (`4V2_loi_2_2021_11_2026_tre3`, p = 0,058). Phương pháp ghi trước coi "đi ngược chiều rõ rệt" là dấu hiệu sai. Hai số này chưa qua ngưỡng 5% nên chưa kết luận là sai, nhưng thẻ phải nêu. Khả năng cao là giá ăn uống biến động riêng (`4_nhom_an_uong`).

### Hiện nay: đúng
Tháng 11/2026 xăng giảm 21,5%, nhóm giao thông kéo CPI xuống 1,05 điểm (c08). Tháng đó diesel chỉ giảm 5,7% (c68), nên không dùng nó để nói giá dịch vụ chậm giảm.

---

## Độ trễ ghi trong thẻ lấy từ đâu

- **Brent, 0 tới 6 tuần:** đây là khoảng an toàn, không phải số đo. Ở thời kỳ chỉnh giá hằng tuần (12/2023–12/2025), phần lớn tới sau một tuần (`1D_e5_nhip7_tuan1`, `1D_e5_nhip7_t50`). Mốc chín phần mười rơi vào tuần 6 (`1D_e5_nhip7_t90`) chỉ khi cắt đúng ở sáu độ trễ; cắt ở 4, 8, 10 hay 12 thì rơi vào tuần 1 (`1D_e5_nhip7_cat4_t90`, `1D_e5_nhip7_cat8_t90`, `1D_e5_nhip7_cat10_t90`, `1D_e5_nhip7_cat12_t90`). Giá còn có thể chỉnh ngay khi vượt ngưỡng, không chờ thứ Năm (x13, x63).
- **USD/VND, để trống:** công thức cho thấy tỷ giá vào giá ngay kỳ sau, nhưng chưa đo được.
- **Thuế, 0 ngày:** cả bốn lần giá trần đổi đúng lúc thuế đổi.
- **Xăng dầu → CPI, 0 tới 1 tháng:** từ tháng 0 sang tháng 1 hệ số đi từ 0,42 lên 0,46, sau đó không tăng rõ nữa (`4C_vung_tre0`, `4C_vung_tre1`, `4C_vung_tre6`).

## Khi nào chấm lại

- Ngay sau 1/1/2027: thuế xăng dầu chắc chắn đổi ở ít nhất một loại nếu không có văn bản mới. Đây là phép thử thật sự ghi trước đầu tiên: số đoán đã nằm trong `3A_2027_*`. Đậu thì xét đưa hướng của thuế lên "cao".
- Khi nghị định cho doanh nghiệp tự đặt giá được ký (x18): độ trễ và vai trò quỹ phải đo lại.
- Thẻ 3 hẹn xem lại trước 15/2/2027, sau khi có CPI tháng 1. Lúc đó chưa có số thì dời ngày, không tính là đã xem lại.
- Muộn nhất 25/12/2027, vì 12 tháng không xem lại thì tự xuống bậc.
