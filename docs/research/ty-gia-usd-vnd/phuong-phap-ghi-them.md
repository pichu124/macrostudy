# Ghi thêm cho thẻ 6: những gì làm sau khi đã thấy kết quả

Tệp `phuong-phap.md` không đổi từ lúc lấy SHA-256. Các phép dưới đây có mã bắt đầu bằng `T_` (tệp `tinh/3_ghi_them.py`), nghĩ ra **sau** khi thấy kết quả, nên không dùng để nâng bậc.

1. **Bỏ 10/2022–1/2023.** Bốn tháng này lên xuống rất mạnh. Bỏ đi thì cách chính còn 0,14 (`T_1A_bo_4_thang`), riêng 2022–2026 còn 0,09, sai số chứa 0 (`T_1A_2022_2026_bo_4_thang`). Con số của giai đoạn gần đây dựa nhiều vào một đợt.
2. **Chỉ 2025–2026.** Ra âm, −0,33 [−0,53 đến −0,13] (`T_1A_2025_2026`), 23 tháng. Quan hệ đảo dấu gần đây. Đây là bằng chứng ngược mạnh nhất.
3. **USD tháng sau với dự trữ.** Gần 0, p = 0,87 (`T_du_tru_usd_thang_sau`). Phép dự trữ `1G_du_tru` không phải do xu hướng chung.
4. **Đếm năm và tháng cùng chiều:** `T_so_nam_cung_chieu`, `T_thang_cung_chieu`.
5. **Để trống mức độ của quan hệ 1.** Luật ghi trước cho phép ghi 0,15–0,25 (tổng 1A–1F). Không ghi, vì: 1B và 1E có khoảng sai số chứa 0; giai đoạn 2022–2026 chứa 0; 2025–2026 đảo dấu; và con số phụ thuộc vào việc Ngân hàng Nhà nước chọn giữ giá hay không. Làm khác theo hướng **thận trọng hơn**. Con số vẫn kể trong thân bài.
6. **Giai đoạn 2022–2025** (`1A_2022_2025`) thêm lúc chạy, không có trong bản ghi trước.
7. **Dự trữ mới nhất** lấy qua Finhay (tháng 8/2026), để ở `du-lieu/CHI_TREN_MAY_TAM_du_tru_finhay.csv`; mã `du_tru_2026_08`, `thang_nk_827` có `dung_ket_noi`.
8. **Các con số giá ngày 25/12/2026** (`T_trung_tam_2026`, `T_tran_25_12`, `T_vi_du_2000`) là phép cộng trừ từ giá báo đăng.

## Thêm sau lượt soát độc lập (mã `S_`, tệp `tinh/5_sau_luot_soat.py`)
9. **Quan hệ 2, dừng mẫu ở 12/2021.** Người soát tìm ra, tôi tính lại và khớp: 3 tháng −0,04 (`S_2A_toi_2021`), 12 tháng −1,06 [−1,54 đến −0,58] (`S_2C_toi_2021`). Phép 12 tháng này còn dùng tỷ giá tới 12/2022; bỏ hẳn số sau 2021 thì −0,91 (`S_2C_toi_2020`). Tôi thêm phép theo thay đổi chênh lệch: vẫn dương, 0,72 [0,09 đến 1,35] (`S_2B_toi_2021`). Hướng hạ từ thấp xuống **rất thấp**, hiện nay từ đúng thành **đang xét**.
10. **Châu Á 2025–2026:** `S_chau_a_2025_2026`, để thấy đảo dấu là riêng của tiền đồng.
11. **Tháng 12/2026:** `S_usd_12_2026`; `S_vcb_2026` so giá bán của cùng một ngân hàng ở hai ngày.
12. **Trần và dự trữ:** `S_tran_cuoi_2025`; `S_thang_nk_2025` chia dự trữ cho nhập khẩu 2025, để thấy tỷ lệ thấp đi vì nhập khẩu tăng.
13. t32 sửa lời: IMF nói tiền đồng yếu đi từ đầu 2025, không phải từ sau tin thuế.

## Các chuỗi tỷ giá khác nhau
Bình quân của Ngân hàng Thế giới là chuỗi chính; 9–11/2026 nối bằng chỉ số giá USD của Cục Thống kê (chuỗi này đo giá bán lẻ). Tỷ giá trung tâm là số Ngân hàng Nhà nước công bố, thường thấp hơn giá thị trường. Giá ngân hàng niêm yết và giá tự do là hai chuỗi khác nữa. Năm 2026 chúng đi ngược nhau: tỷ giá trung tâm lên, giá ngân hàng xuống. Đổi chuỗi có thể đổi dấu của cả năm.

## Dùng chung nguồn với nhóm khác
Chỉ số USD và lãi suất Mỹ lấy từ cùng nguồn với thẻ 4 và 5; lãi suất tiền gửi cùng nguồn với thẻ 7. Vì vậy các thẻ này không độc lập. Không dùng kết luận của các thẻ đó.
