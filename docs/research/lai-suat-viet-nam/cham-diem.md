# Chấm độ tin cậy: thẻ 7 (lãi suất gửi) và thẻ 8 (lãi suất vay)

Chấm ngày 25/12/2026, theo luật dùng ở hai thẻ mẫu. Mã kết quả nằm trong `ket-qua.json`, mã l… trong `bang-chung.json`.

| Thẻ | Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|---|
| 7 | Tín dụng tăng nhanh hơn tiền gửi → lãi suất gửi | thấp | để trống | đang xét |
| 8 | Lãi suất gửi → lãi suất vay | vừa | thấp | đúng |

## Thẻ 7

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình cố tách nguyên nhân (`7A`, `7B`), 246 tháng | như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng | không | không |
| Trừ | không hạ thêm | cách chính có khoảng sai số chứa 0 |
| Ra bậc | **thấp** | **để trống** |

Vì sao:
1. Cách chính không qua ngưỡng: 0,69 [−0,11 đến 1,49] (`7A_chinh_6thang`). Luật ghi trước: chứa 0 thì để trống mức độ.
2. Chuỗi lãi suất gửi của IMF có vẻ là kỳ hạn ngắn, bị trần: đứng ở 14% suốt 13 tháng đúng bằng trần năm 2011 (`R_so_thang_dung_14`, l55), ở 9% từ 6/2012 đúng bằng trần mới (l56), cuối 2021 khớp kỳ hạn 1–6 tháng (l63). Chưa có định nghĩa chính thức. Khi trần siết thì phép đo có thể thấy tác động nhỏ hơn thật; khi trần được nâng thì có thể nhầm trần với chênh lệch. Thêm một lý do không nâng bậc.
3. Cùng chiều: `7B_doi_theo_doi` 1,23, `7A_tu_2012` 0,77, `7A_them_lam_phat` 0,91, `7A_bo2008` 0,48. Không rõ: `7A_3thang` 0,21, `7A_12thang` −0,04, `7A_truoc_2012` 0,37.
4. Hai phép thử theo tháng qua (`7_gia_lai_suat_my`, `7_gia_chenh_lech_nam_sau`). Phép thử của bảng nhiều nước trượt (`7D_gia_nam_sau` −0,18, p < 0,001), nên `7D_nhieu_nuoc` không được tính dù cùng chiều.
5. Phép kiểm thêm sau: tính cả lãi suất điều hành thì còn 0,19 [−0,19 đến 0,57] (`Z7_them_lai_dieu_hanh`). Lãi suất điều hành có thể là nguyên nhân chung, cũng có thể là đường truyền; chưa tách được.
6. **Bằng chứng đỡ mạnh nhất:** 2025–2026 lãi suất gửi tăng nhiều khi lãi suất tái cấp vốn đứng ở 4,5% (l57; l58 cho tới 1/6/2026). Nửa cuối 2026 mới thấy tóm tắt (l92), không tính. Chỉ là một đợt, và Ngân hàng Nhà nước còn tác động bằng bơm hút tiền, nên không nâng bậc.
7. Lời giải thích của Ngân hàng Nhà nước (l09) và IMF (l29) là nhận định, không phải phép đo: không dùng để nâng bậc. l14 và l48 cùng một tờ báo, tính một nguồn.
8. Bằng chứng ngược: 10/2021–7/2022 chênh lệch lớn mà lãi suất gần như đứng yên. Yếu đi vì chuỗi bị trần, và hai lần nâng lãi suất điều hành cũng nâng trần 4% → 5% → 6% (l53, l54). Năm 2008, 2017 và một tháng 2003 không tăng tiếp. Đợt 2011 không kể, vì đã chạm trần; bỏ các tháng đó thì tỷ lệ tăng là 56% thay vì 51% (`R7C_cao_tang_bo_cham_tran`).

**Hiện nay, đang xét:** chênh lệch khép dần, tính chung tới 21/12/2026 mới hết (`7E_chenh_2026-12-21`; riêng tiền đồng từ tháng 8, l26). Từ tháng 10 lãi suất gửi có giảm, nhưng giảm đúng lúc có lệnh giảm (l23, l24). Không tách được hai lý do.

**Độ trễ 0–6 tháng** là khoảng quan sát, không phải số đo chắc: 3 tháng và 12 tháng đều không rõ.

## Thẻ 8

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình cố tách nguyên nhân (`8A`), 237 tháng, và sáu đợt lớn | như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng | một bậc: phép thử ghi trước đều qua | không |
| Trừ | không | không ổn định theo thời kỳ |
| Ra bậc | **vừa** (chạm trần) | **thấp** |

Vì sao hướng là vừa:
1. Khoảng sai số 95% của `8A` (mọi biến thể gộp hai chiều), `8B`, `8D` đều không chứa 0. Riêng chiều lên từ 2012 thì có chứa 0 (`8A_len_6thang_tu_2012`). Cả sáu đợt lớn cùng chiều.
2. Phép thử qua: `8_gia_lai_gui_thang_sau` 0,07 (p = 0,39), `8_gia_lai_vay_my` 0,00 (p = 0,96), `8D_gia_nam_sau` 0,04 (p = 0,12).
3. Phải nói rõ: đã nhìn thấy hai chuỗi thô cùng nhảy trước khi viết cách đo, nên phép thử về hướng khó trượt. Hai phép thử giả thì chưa thấy trước. Đây là vết gợn lớn nhất của bậc này.
4. **Nguyên nhân chung: lãi suất điều hành.** Từ 2012, nó thêm 1 điểm thì sau 6 tháng gửi thêm 0,80, vay thêm 0,62 (`R_dieu_hanh_sang_gui`, `R_dieu_hanh_sang_vay`); IMF thấy cả hai lên khoảng 1 điểm (l61). Nó và lãi gửi tương quan 0,87 (`R_tuong_quan_gui_dieu_hanh`), nên `Z8_them_lai_dieu_hanh` 1,06 [0,70 đến 1,41] khó coi là đã tách được. Chỉ các tháng nó đứng yên: 0,58 [0,09 đến 1,06] (`R8_dieu_hanh_dung_yen`). Đợt 2025–2026, lãi suất tái cấp vốn đứng yên mà cả hai cùng tăng (l58, l59, l60), đỡ hướng này; dùng để giữ bậc, không để nâng.
5. Bằng chứng ngược: 2024–2025 lãi gửi lên, lãi vay xuống (l29, l30, `8E_vay_2024_2025`). Đó là đợt nhỏ, dưới 2 điểm, nên không hạ bậc nhưng đã ghi vào "gãy khi".

Vì sao mức độ là thấp:
1. Khoảng 0,7–1,19 là sai số 95% của cách chính, bản lấy mẫu lại theo khối (`8A_chinh_khoi`). Bản đầu ghi 0,81–0,93, là khoảng giữa năm cách tính; bỏ vì hẹp giả (xem `phuong-phap-ghi-them.md`, mục 7).
2. Từng đợt ra 0,42–1,16 (`8C`). Số 0,42 do đo ba tháng sau đỉnh; đo tại đỉnh thì sáu đợt ra 0,78–1,03, trung vị 0,90 (`R8C_tai_dinh_trung_vi`).
3. Gần đây thấp hơn: từ 2012 là 0,74 [0,56 đến 0,93] (`8A_tu_2012`); từ 2/2015 là 0,50 [0,08 đến 0,91] (`R8_tu_2_2015`), **dưới** khoảng của thẻ; số Thống đốc nêu cho 0,70 (`Z8_thong_doc`). Các số 2026 lại vênh nhau (l10, l36 so với l37).
4. So mức (`8B`) yếu: phần dư không chắc là dừng (`8B_duong_dai_adf_p` 0,14). `8E` chỉ có hai thời điểm, và đổi theo kỳ hạn chọn: 6–12 tháng 0,81, 12–24 tháng 1,19, 1–6 tháng 2,53 (`R8E_ky_han_1_6`, nhóm bị trần).
5. `8D` 0,92 là chuyện nhiều nước, trừ một bậc, nên không dùng làm mức cho Việt Nam.

**Lên nhanh xuống chậm: chưa thấy.** `8A_len_tru_xuong` 0,00 [−0,26 đến 0,26]; từ 2012 sai số quá rộng để kết luận (`8A_len_tru_xuong_tu_2012`).

**Hiện nay, đúng:** năm 2026 lãi gửi và lãi vay cùng tăng (l36, l37), tháng 10 cùng giảm (l24).

**Không nối** sang nợ xấu và giá cổ phiếu: chưa mở được bằng chứng nào đo việc này. Nối sang nhà ở dựa trên l43, l44, l47, còn yếu.

## Khi nào chấm lại
Trước 31/3/2027, khi có số tín dụng, huy động và lãi suất quý 1. Muộn nhất 25/12/2027.
