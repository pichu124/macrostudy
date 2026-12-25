# Làm khác phương pháp ghi trước

`phuong-phap.md` không sửa. Mọi điều dưới đây xảy ra sau khi đã thấy ít nhất một phần kết quả.

1. **Lỗi mã ở 8C.** Bản đầu dò đỉnh và đáy sai nên không ra đợt nào và chương trình dừng. Lúc đó đã thấy phần thẻ 7 in ra (các đợt chênh lệch, bảng chênh lệch) và phép kiểm phần dư của 8B, chưa thấy tỷ lệ nào của 8C. Đã sửa cách dò, giữ nguyên ngưỡng 2 điểm và 1,5 điểm.
2. **Thêm số 21/12/2026** (huy động, tín dụng) vì tìm thấy bài sau khi tính. Chỉ dùng để mô tả.
3. **Các mã bắt đầu bằng Z** là thêm sau, không dùng để nâng bậc:
   - `Z_gui_…`, `Z_vay_…`, `Z_G_…`: đọc thẳng số gốc ở vài tháng để kể chuyện.
   - `Z8_them_lai_dieu_hanh…`, `Z7_them_lai_dieu_hanh`: xem lãi suất điều hành có phải nguyên nhân chung không.
   - `Z8_bo_2015_01`: chuỗi lãi suất vay của IMF nhảy bậc tháng 1/2015.
   - `Z8_thong_doc`: chia hai con số Thống đốc nêu ngày 31/10/2026. Tính ra 0,70, thấp hơn khoảng 0,81–0,93 của năm cách ghi trước. Thẻ nêu riêng (xem mục 7).
4. **7D hỏng** theo luật đã ghi: chênh lệch năm sau "giải thích" lãi suất năm nay (`7D_gia_nam_sau`, p < 0,001, lớn bằng tác động chính). Không dùng 7D làm bằng chứng.
5. **Đợt cuối ở 8C** (2/2023–12/2023) không có số 3 tháng sau vì chuỗi IMF dừng, nên lấy tháng cuối có số.
6. **Chênh lệch số 7E** đặt tên trong `phuong-phap.md` là phần "ngoài mẫu", không có mã riêng; mã `7E_…` là phép trừ thẳng hai con số công bố.

## Đổi sau lượt soát độc lập (25/12/2026)

7. **Đổi quy tắc mức độ của thẻ 8.** `phuong-phap.md` ghi: khoảng từ nhỏ nhất tới lớn nhất của năm cách, ra 0,81–0,93. Nay lấy khoảng 95% của cách chính đã ghi trước, bản lấy mẫu lại theo khối (`8A_chinh_khoi`): 0,70–1,19. Vì sao đổi:
   - khoảng giữa các cách không phải là sai số, và hẹp hơn sai số của từng cách;
   - 8B trượt phép kiểm phần dư (`8B_duong_dai_adf_p` 0,14; từ 2012 là 0,52);
   - 8E đổi từ 0,81 tới 1,19 hay 2,53 tùy kỳ hạn tiền gửi được chọn.
   Quy tắc mới chọn sau khi đã thấy mọi kết quả. Hai mã `8A_chinh_khoi_thap`, `8A_chinh_khoi_cao` chỉ chép lại hai đầu khoảng để bộ kiểm đối chiếu được; không phải phép tính mới.
8. **Các mã bắt đầu bằng R** được tính sau khi soát, không dùng để nâng bậc: `R8_tu_2_2015` (sau chỗ chuỗi vay nhảy bậc 1/2015), `R8_dieu_hanh_dung_yen`, `R_dieu_hanh_sang_gui`, `R_dieu_hanh_sang_vay`, `R_tuong_quan_gui_dieu_hanh`, `R8C_…`, `R8E_…`, `R7C_cao_tang_bo_cham_tran`, `R_so_thang_dung_14`.
9. **Điều chứng minh thẻ 7 sai** được thêm: không kể lúc lãi suất đã chạm trần. Lý do: khi đó lãi suất không thể tăng dù chênh lệch lớn.
