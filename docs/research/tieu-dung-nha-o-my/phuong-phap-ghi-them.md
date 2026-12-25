# Chỗ làm khác `phuong-phap.md`

1. **Mã chuỗi.** DBnomics không có A944RA nên dùng B944RA (xây nhà riêng lẻ) và B292RA (chung cư). FL153065103 là chuỗi tài sản, nên đổi sang FL153165105 (dư nợ vay nhà). Đổi trước khi chạy hồi quy.
2. **Bài Fed 2026-035.** Dùng bản đã sửa (r1), không dùng bản đầu.
3. **Mức độ thẻ 23, lãi vay:** lấy hai đầu sai số 95% của cách chính N1 (`N1_chinh_95_*`), không lấy khoảng giữa các cách, vì sai số của N1 đã rộng hơn chênh lệch giữa N1, N3, N4, N5. N2 (lãi vay 30 năm) cho đầu mạnh hơn, tới −21,4; nêu ở `ket-qua.json`, không đưa vào khoảng vì là loại lãi khác.
4. **Mức độ thẻ 22, thuế quan:** lấy từ bài nghiên cứu (`L_thue_*`), không từ phép B1. Sai số = ±1,96 lần sai số chuẩn trong bảng 3. File cách đo có nói B1 không dùng làm mức độ.
5. **Mức độ thẻ 22, thu nhập:** để trống dù A1 không chứa 0 (luật ghi trước cho phép ghi). Lý do: A2, cùng phép tính từ 2010, gần bằng 0. Đây là quyết định sau khi xem số, theo hướng thận trọng.
6. **Phép thử giả hỏng.** `B1_gia_lap_2017_luong` ra +4,2 [0,5 tới 7,8], đáng lẽ gần 0. Vì vậy bỏ `B1_luong` khỏi phần căn cứ. `B1_gia_lap_2017_gia` qua (−0,1).
7. **Phép nghĩ ra sau khi xem số, mang chữ X:** bỏ quãng đổi thuế 2012Q4–2013Q4; cắt 1985–2009, 2010–2019, từ 2022; đổi nền so sánh của B1 sang 2015–2019 (giá +4,2 [1,4 tới 7,1], lượng −1,8 [−5,6 tới 2,1]); mức mua nội thất, quần áo Mỹ năm 2023; vài số mô tả. Không phép nào dùng để nâng bậc.
8. **Đợt 2023** (lãi tăng tiếp sau 2022) thêm vào danh sách đợt, vì cách tách đỉnh đáy tạo ra hai đợt. Đợt 2026 chưa đủ bốn quý sau.
9. **N7 (lãi các quý sau):** +3,4 [−0,5 tới 7,3]. Qua về hình thức, nhưng sát mức hỏng. Vì vậy mức độ chỉ để thấp.
10. **Lãi bình quân đang trả** (`K_lai_dang_tra_*`): mẫu số là toàn bộ nợ vay nhà của hộ gia đình, nên mức có thể thấp hơn thật. Chỉ dùng xem hướng.
