# Cách đo, viết trước khi tính (25/12/2026)

## Đã thấy gì trước khi viết
- Bốn giá trị cuối của mỗi chuỗi giá cước Destatis (tháng 6–9/2026; quý 4/2025–quý 3/2026), biết là quý 3/2026 cao hơn cuối 2025 nhiều. Chưa xem quanh cuối 2023.
- Kết quả tìm kiếm: Drewry Thượng Hải–Los Angeles khoảng 6.316 USD/công-ten-nơ 40 feet ngày 17/12/2026; World Bank nói cước tới cuối 2024 còn cao hơn trước khủng hoảng Biển Đỏ.
- Số Cục Thống kê: phí vận tải và bảo hiểm hàng nhập (2023–9 tháng 2026), vốn đăng ký và thực hiện 1991–2025, 11 tháng 2026 (đăng ký +72,5%, thực hiện +13,6%), vốn mới theo nước ở vài năm. World Bank: vốn vào ròng của Việt Nam 2008–2025; chưa xem các nước khác.

## Thẻ 32, cước biển
Dữ liệu: Destatis (cơ quan thống kê Đức) qua DBnomics, giá cước tàu chợ theo tháng, 2006–9/2026, tách tuyến châu Á/Úc và tuyến châu Mỹ, hai chiều. Là giá hợp đồng lẫn giao ngay của hãng ở Đức, không phải cước từ Việt Nam. IMF không có chuỗi tải được; các chỉ số Drewry, Thượng Hải bị chặn.

- **C1 (chính), Biển Đỏ.** Tuyến châu Á đi qua Suez, tuyến châu Mỹ thì không. So log(cước châu Á) trừ log(cước châu Mỹ), lấy trung bình hai chiều, tháng 1–3/2024 so với tháng 9–11/2023.
- **C1b, C1c:** riêng chiều vào Đức; riêng chiều ra. **C1d:** 6 tháng (1–6/2024). **C1e:** tuyến châu Phi thay châu Mỹ thì không dùng làm chính vì một phần cũng qua Suez; chỉ báo.
- **Phép thử số không:** làm y hệt C1 ở mọi tháng khác từ 2007 tới 8/2023. Đạt nếu C1 lớn hơn 95% các tháng giả (trị tuyệt đối). Báo thêm khi bỏ 2020–2022.
- **C2, Hormuz 2026.** Xung đột bắt đầu 28/2/2026. So tháng 4–6 và 7–9/2026 với tháng 12/2025–2/2026, cho từng tuyến. Mọi tuyến đều chịu giá dầu nên không có nhóm sạch: chỉ kể, không gọi là tác động nguyên nhân. Báo thêm hiệu châu Á trừ châu Mỹ.
- **C3, nhu cầu.** Hồi quy theo quý: thay đổi 4 quý của log cước chung trên thay đổi 4 quý của log tiêu dùng hàng hóa thật ở Mỹ (BEA), 2007 tới quý mới nhất, sai số Newey–West 4 trễ. Thử: quý sau của tiêu dùng không được giải thích tốt hơn quý này; bỏ 2020–2022.
- **C4, cước chiếm bao nhiêu trong giá hàng.** (a) phí vận tải và bảo hiểm hàng nhập chia kim ngạch nhập khẩu, theo năm và theo đoạn trong năm, số Cục Thống kê. (b) biên CIF–FOB của OECD (2022) cho Mỹ, Đức, Nhật nhập từ Việt Nam theo mặt hàng. (c) nhân ra: cước tăng 50% thì giá hàng tới nơi tăng bao nhiêu nếu người mua chịu hết.
- **Sai khi:** C1 âm hoặc nằm trong 95% phép giả; C3 ra âm.

## Thẻ 33, vốn đầu tư trực tiếp nước ngoài
- **F1 (chính), thuế Mỹ – Trung 2018.** World Bank, vốn vào ròng/GDP. Việt Nam trừ trung bình các nước so sánh (Thái Lan, Malaysia, Indonesia, Philippines, Ấn Độ, Bangladesh, Campuchia), 2018–2024 so 2013–2017. Phép giả: coi lần lượt từng nước kia là "Việt Nam". Đạt nếu Việt Nam đứng nhất hoặc nhì trong 8. F1b: đô la, log. F1c: bỏ 2020–2021. F1d: mốc giả 2013 (2013–2017 so 2008–2012).
- **F2, đăng ký báo trước thực hiện bao nhiêu.** Thay đổi log vốn thực hiện năm nay trên thay đổi log vốn đăng ký năm nay và năm trước, 1995–2025, và 2010–2025. Đếm số năm hai số đi ngược nhau.
- **F3, ai mang vốn tới.** Phần của Trung Quốc và Hồng Công trong vốn cấp mới, theo năm có số ở Cục Thống kê, so với Nhật và Hàn. Chỉ là phép đếm.
- **F4, sau tháng 4/2025.** Vốn thực hiện, đăng ký và vốn cấp mới so cùng kỳ, theo đoạn có số, trước và sau khi Mỹ báo thuế. Không có nhóm so sánh, chỉ kể.
- **F5, thuế tối thiểu toàn cầu từ 1/1/2024.** Không đủ số để tách; chỉ kể vốn 2023–2026 và văn bản.
- **Sai khi:** F1 âm hoặc đứng từ thứ tư trở xuống trong 8.

Mọi cấu hình đã chạy đều ghi vào ket-qua.json.
