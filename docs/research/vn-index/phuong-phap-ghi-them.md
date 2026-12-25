# Ghi thêm sau khi tính (thẻ 10)

`phuong-phap.md` giữ nguyên. Các chỗ làm khác hoặc thêm:

1. **10D** định dùng World Bank hoặc Cục Thống kê cho ba đợt sau 4/2017. Đã dùng chỉ số Finhay nối vào IFS, vì cần đúng tháng. Do đó `10D_so_dot_nguoc_chieu` và `10D_sau_2011` mang `dung_ket_noi: true`. Kiểm bằng số công khai theo năm: 2011–2020 tăng 64% bằng USD (`10D_kiem_wb_2011_2020`), 2022 giảm 33,68% (`10D_kiem_nso_2022`), 2023 tăng 14,9% (`10D_kiem_wb_2023`). Cùng chiều với số Finhay.
2. **Thêm sau khi thấy kết quả:** `10A_tu_2010`, `10C_bo_VN`, `10C_truoc_2008`, `10C_tu_2008`, `10B_tru_nuoc_khac`, `10D_truoc_2011`, `10D_sau_2011`, `10K_tu_2012`. Không dùng để nâng bậc.
3. **Phép tính mức P/E 2021 và 2022** (`10E_2021_*`, `10E_eps_2022`, `10E_pe_15_11_2022`) ghép số của nhiều công ty chứng khoán, cách tính có thể khác nhau. `10E_2021_phan_pe` chỉ là một biến thể của `10E_2021_pe_hai_moc`; cách dùng lợi nhuận +43% cho dấu ngược lại, nên thẻ không nêu P/E đổi bao nhiêu trong 2021.
4. **`10K_2026_pe_tho_29`, `10K_2026_pe_tho_60`** lấy mức tăng lợi nhuận nửa năm và chín tháng thay cho cả năm, bỏ qua cổ phần phát hành thêm. Quá thô nên không đưa vào thân bài.
5. Chỉ gom được 10 mốc P/E, không cùng cách tính, dưới ngưỡng 20 đã ghi trước. Vì vậy `muc_do` để trống dù 10C không chứa 0.
6. Chỉ số ở 10B, 10C tính bằng USD, nên gồm cả phần đồng tiền mất giá.
7. **Thêm sau lượt soát độc lập** (người soát nêu, chúng tôi tự chạy lại):
   - `10C_noi_te`, `10C_usd_cung_mau`, `10C_noi_te_lai_suat_nam_truoc`: đổi chỉ số từ USD về nội tệ bằng tỷ giá bình quân năm của World Bank (`du-lieu/wb-ty-gia.csv`). Chỉ gần đúng, vì chỉ số là cuối năm còn tỷ giá là bình quân. Bỏ hai nước-năm đổi sang euro (Pháp, Hà Lan 1999). Ra −1,2 [−2,5 tới +0,07]; người soát ra −1,3 [−2,6 tới −0,02], vì chọn mẫu hơi khác.
   - `Z3_10C_*`, `10C_*_cung_nam_sau`: lãi suất năm sau. Phải ra 0 nhưng không.
   - `10B_bo_2008`, `10B_noi_te`, `10B_noi_te_bo_2008`.
   - Kết quả làm hướng "lãi suất" hạ từ thấp xuống rất thấp.
8. Phép kiểm công khai cho 10D năm 2022 không phủ quãng 3–12/2021.
