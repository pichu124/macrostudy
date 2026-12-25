# Chấm độ tin cậy: thẻ 6 (usd-vnd)

Chấm ngày 25/12/2026, theo mục 4.3 của bản thiết kế. Mã t… nằm trong `bang-chung.json`, mã khác trong `ket-qua.json`.

| Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|
| USD thế giới mạnh lên → USD/VND tăng | thấp | để trống | đang xét |
| Lãi suất Mỹ trừ Việt Nam rộng ra → USD/VND tăng | rất thấp | để trống | đang xét |

Bản này đã sửa sau lượt soát độc lập (mã S_…). Bản đầu chấm quan hệ 2 là thấp, đúng.

**Số lấy qua kết nối:** `du_tru_2026_08`, `thang_nk_827` (Finhay) chỉ để kể tình hình, **không** làm căn cứ cho bậc hay cho "hiện nay" của quan hệ nào.

## Quan hệ 1: USD thế giới

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình thống kê theo tháng, 131 tháng | như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng | không | không |
| Trừ | không hạ thêm | để trống |
| Ra bậc | **thấp** | **để trống** |

Vì sao hướng là thấp:
1. Cách chính ra 0,21 [0,01 đến 0,40] (`1A_chinh`): vừa đủ khác 0. Cùng chiều ở mọi cách tính, nhưng `1B_usd_nuoc_giau` và `1E_7_thang` có sai số chứa 0.
2. Đỡ thêm: sức ép hiện ở dự trữ (`1G_du_tru` −1,45, sai số không chứa 0, một phần là do định giá lại); đô la Hồng Kông ra gần 0 (`nuoc_hkd`); USD tháng sau không đoán được tỷ giá (`thu_usd_thang_sau`, p = 0,45); dịch vòng không ra số nào lớn bằng (`thu_dich_vong`). Các phép ghi trước đều qua, lẽ ra được xét nâng một bậc.
3. **Không nâng, vì bằng chứng ngược.** 2022–2026 sai số chứa 0 (`1A_2022_2026`), bỏ bốn tháng căng nhất thì còn 0,09 (`T_1A_2022_2026_bo_4_thang`). Riêng 2025–2026 đảo dấu, −0,33 [−0,53 đến −0,13] (`T_1A_2025_2026`, tính thêm sau). 5 trong 11 năm đi ngược (`T_so_nam_cung_chieu`).
4. Không hạ xuống rất thấp vì năm đi ngược có lý do đã được ghi trong nguồn khác (t12 cho 2025; t23, t28 cho 2026). Các lý do này tìm sau khi thấy số, nên chỉ để giữ bậc.

Vì sao mức độ để trống: luật ghi trước cho phép 0,15–0,25 (tổng `1A`–`1F`), nhưng con số đổi theo giai đoạn và theo việc Ngân hàng Nhà nước có giữ giá hay không. Để trống là thận trọng hơn luật; đã ghi ở `phuong-phap-ghi-them.md`, mục 5. Độ khớp cũng thấp (`1A_R2` 0,15).

**Hồi quy tháng có thể yếu giả tạo:** 2016–2021 có 50% số tháng đứng yên (`dung_yen_2016_2021`). Số 0,2 là phần sức ép còn lọt ra giá, có thể thấp hơn sức ép thật. Lý lẽ này không giải thích được 2025–2026: từ đầu 2025 Ngân hàng Nhà nước thôi bán giao ngay (t10), mà bảy đồng tiền châu Á cùng kỳ vẫn khoảng +0,78 (`S_chau_a_2025_2026`). Chuyện đảo dấu là riêng của tiền đồng.

**Hiện nay, đang xét:** 7–11/2026 USD thế giới lên 1,8%, USD/VND giảm 2,3% (`dot_2026_7_11_usd`, `dot_2026_7_11_vnd`): ngược. Tháng 12 USD thế giới lên 1,9% (`S_usd_12_2026`) và giá ngân hàng cũng tăng lại (t25), tức cùng chiều trở lại, nhưng cùng lúc Ngân hàng Nhà nước đặt giá mua (t24). Chưa đủ để ghi là gãy hay đúng. Nếu quý 1/2027 vẫn ngược thì nên đổi thành gãy.

## Quan hệ 2: chênh lệch lãi suất

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Mô hình thống kê, 91 tháng; nhận định của hai cơ quan | như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Cộng | không | không |
| Trừ | một bậc: có bằng chứng ngược | sai số cách chính chứa 0 |
| Ra bậc | **rất thấp** | **để trống** |

Vì sao:
1. Cách chính 0,17 [−0,03 đến 0,37] (`2A_chinh`): chứa 0.
2. **Bằng chứng ngược, lý do hạ bậc.** Dừng mẫu ở 12/2021 thì cách chính về −0,04 [−0,31 đến 0,23] (`S_2A_toi_2021`), phép 12 tháng ra −1,06 [−1,54 đến −0,58] (`S_2C_toi_2021`); bỏ hẳn mọi số sau 2021 vẫn −0,91 (`S_2C_toi_2020`). Dấu dương của `2A` và `2C` chỉ đến từ 2022–2023, tức một đợt. Mẫu 2007–2023 cũng ra âm ở cả ba cách, sai số chứa 0.
3. Đỡ hướng này: đo theo thay đổi chênh lệch thì dương cả trước 2022, 0,72 [0,09 đến 1,35] (`S_2B_toi_2021`; cả mẫu là `2B_doi_chenh_lech`). Người soát không nêu phép này. Vì nó và vì lời của Bộ Tài chính Mỹ, IMF (t07, t09, t12), quan hệ còn được giữ lại chứ không bỏ.
4. Luật sai ghi trước nói về cách chính trên mẫu chính, nên chưa bị chạm. `S_2C_toi_2021` là phép thêm sau, chỉ dùng để hạ, không dùng để tuyên bố sai.
5. Phép thử với đồng baht qua (`thu_baht`).
6. t33 (chưa mở được toàn văn) nói phản ứng với Fed không rõ rệt: bằng chứng ngược chưa xác nhận.

**Hiện nay, đang xét:** phép đo dừng 12/2023. t23 là nhận định của một công ty chứng khoán hồi tháng 6/2026, khi Fed còn 3,5–3,75%; nay Fed 4–4,25% (t39, t34). Ngày 23/12 lãi qua đêm tiền đồng 2,23% nhưng kỳ hạn 1 tháng 8,68% (t40), nên chênh lệch tùy kỳ hạn. Cùng lúc có vay nước ngoài (t28), xuất siêu ba tháng (t38) và hoán đổi ngoại tệ: chưa tách được.

## Điều người đọc lại nên soi
- Chuỗi 9–11/2026 nối từ chỉ số giá USD của Cục Thống kê; đổi sang tỷ giá trung tâm thì 2026 đổi dấu (`T_trung_tam_2026`).
- Dự trữ 8/2026 lấy qua Finhay, chưa đối chiếu được với số Ngân hàng Nhà nước.
- "Tháng nhập khẩu" của thẻ chia cho nhập khẩu bình quân 11 tháng 2026; IMF chia cho nhập khẩu dự kiến nên ra 2,5 tháng cho cuối 2024 (t11).
