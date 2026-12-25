# Làm khác hoặc làm thêm so với `phuong-phap.md`

Ghi ngày 25/12/2026, SAU khi đã thấy kết quả lần chạy đầu. Vì vậy mọi phép dưới đây chỉ để hiểu thêm, không được dùng để nâng bậc.

1. **Kết quả chính ngược với điều thẻ định nói.** Cách A ở h = 20 ra số âm (−1,34%, khoảng −7,90 tới 4,23). Theo mục 6 đã ghi trước, câu "căng thẳng vùng dầu làm giá tăng" không được đỡ. Giữ nguyên, không đổi danh sách.
2. **Tách thẻ thành hai quan hệ:** căng thẳng nói chung, và nguồn cung mất thật. Bản cách đo đã định sẵn hai nhóm; việc biến chúng thành hai dòng trong thẻ là quyết định sau khi xem kết quả.
3. **Đo giá chạy trước** (`truoc_*`): thay đổi từ 60 phiên trước tới 5 phiên trước ngày trong danh sách. Lý do: danh sách báo chí hay rơi vào lúc cao trào (Bão táp Sa mạc 1991, Iraq 2003), khi nỗi sợ đã nằm sẵn trong giá.
4. **Bỏ những đợt trùng khủng hoảng cầu** (`L1_bo_cau`): 2008-08-12, 2014-09-01, 2020-01-07. Ba đợt này rơi trước lúc giá sập vì kinh tế thế giới, dầu đá phiến và dịch bệnh.
5. **Đếm riêng** số đợt có đỉnh từ 10% và số đợt mất nửa phần tăng trong 60 phiên (`dem_*`).
6. **Hai bản Brent:** DBnomics và kho GitHub khớp nhau ở 9.005 trên 9.008 ngày chung; ba ngày lệch là 28 và 29/12/2016, 16/4/2018. Dùng DBnomics tới 8/6/2026, sau đó GitHub.

Thêm sau lượt soát thứ nhất (25/12/2026), cũng không dùng để nâng bậc:

7. **Sai số theo chính các đợt** (`*_t95_h20`): khoảng 95% theo phân phối t, bên cạnh cách so với ngày ngẫu nhiên. Kết quả: cả hai quan hệ đều có khoảng chứa 0, nên bỏ trống mức độ.
8. **Vùng dầu theo cách chia trước 7/2025.** Người soát báo từ 7/2025 Ngân hàng Thế giới xếp Afghanistan (và có thể cả Pakistan) vào Trung Đông, Bắc Phi; tôi chưa mở được nguồn. Thử thêm (`L1_them_afghanistan*`): trung bình từ −1,3% thành −2,0% rồi −2,3%, kết luận không đổi.
9. **Bình quân 2026** (`nam_2026`): 1/1 tới 22/12, giá giao ngay.
10. **Giao ngay trừ giao sau** (`chenh_*`): giá EIA trừ giá Finhay mã BZ, chỉ ngày có cả hai, nên có `dung_ket_noi: true`. Chuỗi Finhay nằm ở `CHI_TREN_MAY_TAM_finhay_bz.json`, không đưa lên repo. Giới hạn: Finhay không nói rõ là hợp đồng tháng nào, có ngày có vẻ đã chuyển sang hợp đồng xa hơn; một phần chênh có thể do kỳ giao.
