# Chỗ làm khác `phuong-phap.md`

- **Nối chuỗi xuất khẩu (E).** Lần chạy đầu nối thẳng mức IMF với Cục Thống kê; hai nguồn lệch 5% đầu 2025 (`noi_chuoi_xk`). Đã đổi: nhịp tăng tính riêng từng nguồn, IMF tới 2024, Cục Thống kê từ 2025. Kết quả gần như không đổi (0,6385 thành 0,6344); số cũ giữ ở `E1_noi_muc`.
- **Số lần sự kiện (C1).** Đã ghi "5/6". Danh sách thật có 7 sự kiện (8/2015 và sáu lần đổi dự trữ ngoại tệ). Được 4/7, không đạt theo cách đếm nào. Ngày của sáu lần sau lấy từ tóm tắt tìm kiếm, chưa mở nguồn gốc. Cả ba lần giảm dự trữ đều ra sai hướng hoặc bằng 0, bốn lần còn lại đúng hướng; nhận xét này có sau khi thấy số, không dùng để chấm.
- **Phép thử của G.** Dời đúng một năm thì chồng lên lúc đã có thuế, nên cắt kỳ sau ở 2/2025.
- **Làm thêm sau khi thấy kết quả, không dùng nâng bậc:** `G2_truoc_dieu_tra`, `X_*`, `cny_*`, `D5_te_yeu_5`, `D6_*`.
- **F.** Phép thử giá quý sau không ra 0 (−0,89). Thay đổi một năm của hai quý liền nhau chồng lên nhau, nên cách này không tách được trước và sau. Quan hệ giá để rất thấp, không ghi mức độ.
- **Sửa nhãn.** Biểu V05 năm 2026, khối Trung Quốc: ba dòng bông, bánh kẹo, điện thoại lệch nhãn. Sửa trong `tinh/1_gom.py`, dựa vào mức của 2025.
- **Quan hệ thứ ba của thẻ 25** (thuế chống bán phá giá) có trong phương pháp từ đầu (mục G), ngoài hai nguyên nhân mà đề bài gợi ý.

## Sau khi có người soát (25/12/2026)

- Thẻ 24: bỏ mối nối sang USD/VND dù luật ghi trước cho phép, vì mối này chỉ hiện từ 2025 (`S_D_2022_2024`, `S_D_2025_2026`) và đồng baht cũng cho kết quả gần giống. Điều hành hạ còn rất thấp.
- Thẻ 25: thuế thép hạ còn thấp, vì phần của Trung Quốc đã giảm từ trước khi có thuế (`S_phan_thep_*`). Ví dụ hạt nhựa sửa lại theo giá so với nơi khác.
