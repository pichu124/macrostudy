# Ghi thêm cho phuong-phap.md (viết SAU khi thấy kết quả đầu tiên, 25/12/2026)

Kết quả đầu tiên: phép chính T1 cho hàng chịu thuế ra số DƯƠNG (+12%, khoảng −0,4 tới +39%), tức là ngược dấu với giả thuyết thuế (−). G2 (nước giả) hỏng: EU cũng hơn Nhật, Hàn, Úc 10,7%, khoảng không chứa 0.

Các phép dưới đây nghĩ ra sau khi đã xem, nên chỉ để giải thích, không dùng để lên bậc. Mã của chúng bắt đầu bằng `X_`.

1. Bỏ đồ chơi (nhảy +238% sang Mỹ), rồi bỏ cả gỗ: xem con số chính có dựa vào một mặt hàng không.
2. Hàng Mục 232 (thép, xe và phụ tùng, sản phẩm cao su, dây điện): thuế này áp với gần như mọi nước, nên ít có lợi thế chuyển đơn từ Trung Quốc.
3. Biến thể của hồi quy AI: dừng ở 2025; dùng đầu tư đã bỏ giá; thêm tiêu dùng.
4. Hồi quy nhu cầu trên số Việt Nam ghi 2021–2026, vì số IMF dừng ở 5/2025.
5. Từng tháng 2025–2026, và quý 1/2025 (trước khi có thuế).

Khác bản ghi trước: năm 2019 không có tệp V04 trên trang Cục Thống kê (tìm không thấy), nên đổi 4 quý bắt đầu từ 2021Q1. "Nội thất không phải gỗ" không có dòng riêng cho Mỹ nên nhóm chịu thuế còn 17 mặt hàng. Tiêu dùng hàng hóa thật lấy chỉ số lượng (bảng BEA 2.3.3) vì bảng 2.3.6 chỉ có từ 2007.

6. Khoảng `muc_do` của quan hệ AI là hai đầu sai số 95% của phép hồi quy ghi trước (`T3_hoiquy_my`). Phương pháp gốc không nói sẽ ghi khoảng nào; chọn cách ghi này sau khi đã xem số.

## Sửa sau lượt soát độc lập (25/12/2026)

7. **Chỗ làm khác mà chưa khai:** phương pháp ghi "bỏ 2008–2009", mã lại bỏ 2008–2010 (`T4_bo_2008_2010`, 1,32; 0,05 tới 2,58). Đã thêm phép đúng phương pháp: `T4_bo_2008_2009`, 1,34 (0,12 tới 2,56). Kết quả gần như nhau.
8. **Sức mua dựa vào hai cú sốc.** Bỏ 2008–2010 và 2020–2021: `X_bo_hai_cu_soc` 1,53 (−1,50 tới 4,57). Riêng 2010–2019: `X_2010_2019` 0,91 (−1,89 tới 3,71). Phép chính chỉ giải thích khoảng 5% biến động (`X_r2_suc_mua`). Vì vậy bỏ con số mức độ, hạ hướng từ vừa xuống thấp.
9. **Đồ gỗ xếp lẫn.** Phương pháp nói để ngoài hàng Mục 232, nhưng "Gỗ và sản phẩm gỗ" của Cục Thống kê gồm cả ghế bọc nệm, tủ bếp, tủ nhà tắm (Mục 232, 25%) lẫn đồ gỗ thường, không tách được. Nhóm đã chốt trước nên giữ nguyên phép chính; bỏ gỗ thì phần hơn là 18,4% (`T1_P_bo_hang_go`), dấu không đổi.
10. **AI, phần riêng của Mỹ:** máy tính sang Mỹ trừ máy tính sang nơi khác, theo đầu tư của Mỹ: `X_ai_rieng_my` 0,27 (−0,09 tới 0,64). Tức là một phần là nhu cầu toàn cầu.
11. **Bỏ ước tính "40 xu ở lại Việt Nam"** (`X_o_lai_viet_nam`): IMF không nêu năm, hai vế khác cách tính.
12. Đồ chơi sang Mỹ tăng 238% có thể do máy chơi game mới lắp ở Việt Nam; người soát chỉ thấy ở tóm tắt, chưa xác nhận.
