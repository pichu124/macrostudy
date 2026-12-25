# Ghi thêm sau khi tính (25/12/2026)

1. **Phép thử số không của A hỏng**: nợ xấu đã giảm trước đợt tín dụng (a1-gia âm rõ). Vì vậy làm thêm `a1-them-*`: giữ cố định mức nợ xấu ban đầu và đà giảm trước đó. Phép này nghĩ ra **sau** khi thấy kết quả, không dùng để nâng bậc.
2. **Phép thử số không của B** qua với số nhà bán, **hỏng với giá nhà** ở phép chính (b1-gia-gia-nam-sau dương rõ), qua khi thêm hiệu ứng từng quý. Đọc giá nhà bằng b1-quy-gia-*.
3. **B2**: cửa sổ 8 quý cắt cụt nhiều nước, số bán còn giảm khi hết cửa sổ. Làm thêm `b2-them-*` với 12 quý. Tổng 4 quý cũng làm số bán trễ hơn thật khoảng một, hai quý, nên phép đo đáy bất lợi cho câu "lượng đổi trước".
4. **C**: không tìm được chuỗi lãi suất vay mua nhà theo quý của Việt Nam, nên không đếm số quý cùng dấu như đã định. Chỉ kể bằng lời.
5. Quý 1/2022 chỉ có 20.325 giao dịch trong khi quý 2 suy ra khoảng 69.100: nhiều khả năng số tỉnh báo cáo khác nhau. Vì vậy c-gd-2023q1 và c-gd-2023q2 không dùng trong thẻ.
6. Ba bước chạy: `tinh/tai_so_lieu.py` và `tinh/tai_fsi.py` tải số; `tinh/tinh.py` tính, khoảng 7 giây.
7. Đơn vị của `b1-*` là 100 × chênh lệch log. −11 tương ứng khoảng −10,4% tính thường; thẻ viết "khoảng 11%".
8. A1: nợ xấu của nước khác cũng có thể bị giãn nợ, bán nợ làm thấp đi như ở Việt Nam; phép đo không chỉnh được chuyện này.
9. B1 dùng giá danh nghĩa, chưa trừ lạm phát. Đợt 2022–2023 lạm phát cao nên giá thật giảm nhiều hơn số trong bảng.

## Sau lời soát độc lập (25/12/2026)

10. Thêm ba kết quả, đều nghĩ ra **sau** lời soát, chỉ để kể tình hình, không dùng để đổi bậc:
    - `c-kd-2026-08`: vay kinh doanh bất động sản 2,594 so với 2,16 triệu tỷ. Hai số cùng tên gọi, ở hai văn bản, không văn bản nào nêu định nghĩa. Bản tóm tắt tìm kiếm ghi +19,59% (n72, chưa mở được trang), gần khớp.
    - `c-mua-nha-2026-08`: phần còn lại, lấy tổng 5,23 trừ 2,594 (triệu tỷ). Ra khoảng +2%, trong khi bản tóm tắt ghi +1,02%: lệch ngoài khoảng làm tròn, nên phạm vi tổng dư nợ có thể khác.
    - `c-tyle-noxau-bds-2024`: tỷ lệ nợ xấu nhà đất cuối 2024 so cuối 2023, tính từ hai mức tăng trong cùng một nguồn (n09).
    Khoảng không chắc của hai số đầu chỉ là do làm tròn, không phải sai số thống kê.
11. `c-gd-2025q2` (+33%) dùng một số **suy ra**: 26.567 chia 77,1%, không phải số Bộ Xây dựng công bố cho quý 2/2025.
12. `hien_nay` của thẻ 12 đổi từ `dung` sang `dang_xet`: bản đầu chỉ kể các quý thuận chiều. Bậc tin cậy hai thẻ giữ nguyên.
13. Trang bị mạng chặn khi thử mở số quý 3/2026 và số tách chủ đầu tư, người mua: vnbusiness.vn, vietbao.vn, cafef.vn, vcci.com.vn. Vì vậy n72, n76, n77 chỉ là tóm tắt, không nằm trong `bang_chung` của thẻ.
