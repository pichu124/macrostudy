# Chấm độ tin cậy cho thẻ 15 (gia-vang)

Chấm ngày 25/12/2026, theo mục 4.3 của bản thiết kế. Mã v… ở `bang-chung.json`, mã khác ở `ket-qua.json`. Phép có mã P_, N_, F_ nghĩ ra sau khi thấy kết quả, không dùng để nâng bậc.

| Quan hệ | Hướng | Mức độ | Hiện nay |
|---|---|---|---|
| Lợi suất thực 10 năm của Mỹ → vàng (−) | thấp | để trống | đang xét |
| USD mạnh lên → vàng (−) | thấp | rất thấp | đúng |
| Ngân hàng trung ương mua → vàng (+) | rất thấp | để trống | đang xét |

## 1. Lợi suất thực → vàng

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Hồi quy theo tháng có kèm USD; nghiên cứu theo ngày quanh tin bất ngờ (v09, v10) | Như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Trừ | Không cộng gì: phép theo tháng gần với "đi cùng" hơn là tách nguyên nhân; v09 không đo thẳng lợi suất thực | Bỏ hẳn: hai giai đoạn cho hai số khác nhau |
| Ra bậc | **thấp** | **để trống** |

- Cả giai đoạn −7,9 (−11,1 tới −4,7), n = 250 (`A_r`); Huber −8,4 (`A2_r`); 3 tháng không chồng −9,7 (`A3_r`). Hai phép thử phải ra số không đều qua.
- **Tiêu chuẩn "vỡ" ghi trước đã xảy ra:** 2006–2021 là −10,2, 2022–2026 còn −2,9 (−7,0 tới 1,2); chênh 7,3 điểm, p = 0,015 (`gay_2022_r`). Bỏ lần lượt từng tháng, p lớn nhất 0,028.
- Vì sao không ghi "gãy": hệ số từ 2022 vẫn âm, năm 2026 vẫn đúng chiều; đứng một mình thì −8,6 (−11,6 tới −5,6, `P_mot_bien_2022_r`), so với −12,0 trước 2022. Lợi suất và USD đi cùng nhau chặt hơn (0,57 so với 0,34). Phép này thêm sau, nên chỉ đủ để ghi "đang xét", không đủ để ghi "đúng".
- Ngoài mẫu: đoán −11%, thật +113% (`ngoai_mau_doan`, `ngoai_mau_that`).

## 2. USD → vàng

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Hồi quy theo tháng có kèm lợi suất thực; tương quan của IMF (v05); v11 | Như bên |
| Khởi điểm, trần | thấp, trần vừa | thấp, trần vừa |
| Trừ | Không cộng: một phần là đổi đơn vị, không phải tác động kinh tế | Một bậc: số từ 2022 (−1,6) nằm ngoài khoảng ghi trong thẻ |
| Ra bậc | **thấp** | **rất thấp** |

- −0,83 (−1,29 tới −0,37) cả giai đoạn; −0,65 trước 2022; −1,64 (−2,51 tới −0,78) từ 2022. Âm ở mọi cách tính và mọi giai đoạn đã chạy.
- Không khác rõ với −1 (p = 0,46 cả giai đoạn; 0,15 từ 2022).
- Hiện nay **đúng**: 2024–2026 là −2,1 (−3,3 tới −0,9); 9–11/2026 USD lên 3,0%, vàng giảm.

## 3. Ngân hàng trung ương mua → vàng

| | Hướng | Mức độ |
|---|---|---|
| Loại bằng chứng | Hồi quy theo quý; nhận định của IMF, Fed | Như bên |
| Khởi điểm, trần | rất thấp, trần thấp | |
| Trừ | Đã ở đáy; tiêu chuẩn "coi là sai" ghi trước đã xảy ra | Bỏ hẳn |
| Ra bậc | **rất thấp** | **để trống** |

- C: −2,3 (−3,7 tới −0,9) mỗi 100 tấn, n = 61; C3 (quý trước) −1,1 (−3,6 tới 1,5). Cả hai âm, trái chiều "+" trong thẻ. Thẻ giữ chiều "+" vì đó là chiều cần kiểm và số đo thiếu nhiều, không phải vì đã chứng minh.
- Số IMF chỉ có phần đã báo cáo, dừng ở quý 2/2025. World Gold Council ước cao hơn gấp đôi từ sau 2021 (v20); bản gốc bị mạng chặn nên chỉ đọc qua báo.
- Chiều ngược: v17 (lãi suất Mỹ thấp thì tỷ trọng vàng tăng) cho thấy có nguyên nhân chung. `C_nguoc` không rõ.
- Đỡ: v13, v19, v24, đều là nhận định. Ngược: v21, v22, v23, cùng một ghi chú của nhân viên Fed.

## Lúc hoảng loạn

Chỉ đếm, không chấm. Ngưỡng VIX 40 ghi trước; đợt 2008 rơi vào 29/9 nên "tháng đó" gần như chưa tính cú rơi tháng 10. Bình quân tháng che mất các cú bán vài ngày (tháng 3/2020 chỉ −0,3%). Từ 20/2 tới 10/4/2026 VIX cao nhất 31,05, nên đợt chiến sự 2026 nằm ngoài phép đếm.

## Giới hạn chung

- Giá vàng theo tháng, nên không làm được phép quanh ngày họp Fed như thẻ 5; giá ngày chỉ có ở Finhay, không dùng để chấm.
- Bộ số vàng là World Bank Pink Sheet qua kho GitHub datasets/gold-prices (kho ghi giấy phép PDDL). Đối chiếu IMF 1990–6/2025: lệch trung bình 0,09%, lớn nhất 0,75%; hai mức đổi IMF nêu cho 2025–2026 cũng khớp (44,2 so với 44,4; −9,2 so với −9,1).
- Thẻ này dùng chung lợi suất và chỉ số USD với thẻ 4, 5: không phải bằng chứng độc lập của nhau.

## Sau khi có người soát (25/12/2026)

- USD: khoảng mức độ nới ra −2,5 tới −0,4, để chứa cả ước lượng riêng từ 2022.
- Độ trễ ghi 0 tháng, vì chưa thử được độ trễ dài hơn.
- Lợi suất thực: thẻ nói thẳng là đã đạt tiêu chuẩn "vỡ" ghi trước; giữ "đang xét" là phán đoán.
