---
id: vn-gia-xang
ket_qua: Giá xăng dầu bán lẻ Việt Nam
quan_he:
  - nguyen_nhan: Giá dầu Brent
    chieu: "+"
    muc_do: {thap: 5.1, cao: 7.5, don_vi: "% giá bán lẻ / +10% Brent, ở giá và thuế năm 2025", cach_tinh: [1A_e5_pct_2025, 1A_ron95_pct_2025, 1A_diesel_pct_2025, 1B_e5_pct_2025, 1B_ron95_pct_2025, 1B_diesel_pct_2025, 1C_e5_pct_2025, 1C_ron95_pct_2025, 1C_diesel_pct_2025, 1D_e5_pct_2025_tuan12, 1D_ron95_pct_2025_tuan12, 1D_diesel_pct_2025_tuan12]}
    do_tre: {tu: 0, den: 6, don_vi: tuần}
    tin_cay_chieu: vua
    tin_cay_muc_do: thap
    hien_nay: dung
    dung_khi:
      - Nhà nước tính giá trần theo công thức, chỉnh hằng tuần hoặc sớm hơn khi vượt ngưỡng
      - giá xăng dầu đã lọc trên thế giới đi cùng dầu thô Brent
      - thuế và quỹ bình ổn đứng yên
    gay_khi:
      - quỹ bình ổn chi ra hoặc thu vào nhiều
      - giá xăng, dầu diesel đã lọc tách khỏi Brent, như diesel đầu 2026
      - doanh nghiệp được tự đặt giá (nghị định mới là dự thảo)
    bang_chung: [x04, x08, x09, x10, x13, x63, x69, x35, x59, x68, x60, x18, x43, x45, x41, x42]
  - nguyen_nhan: Tỷ giá USD/VND
    chieu: "+"
    muc_do: {thap: null, cao: null, don_vi: "% giá bán lẻ / +1% USD/VND", cach_tinh: []}
    do_tre: {tu: null, den: null, don_vi: tuần}
    tin_cay_chieu: rat_thap
    tin_cay_muc_do: null
    hien_nay: dang_xet
    dung_khi:
      - công thức giá còn nhân giá thế giới với tỷ giá
    gay_khi:
      - công thức hoặc tỷ giá dùng để tính thay đổi
    bang_chung: [x58, x06, x47]
  - nguyen_nhan: Thuế xăng dầu
    chieu: "+"
    muc_do: {thap: 0.79, cao: 1.02, don_vi: "đồng giá bán lẻ / mỗi đồng thuế tính theo luật", cach_tinh: [3B_2023-01-01_e5, 3B_2023-01-01_ron95, 3B_2023-01-01_diesel, 3B_2025-07-01_e5, 3B_2025-07-01_ron95, 3B_2026-07-01_e5, 3B_2026-07-01_e10, 3B_2026-11-01_e5, 3B_2026-11-01_e10, 3C_2026-07-01_e5, 3C_2026-11-01_e5, 3D_hoiquy_e5_chinh, 3D_hoiquy_ron95_chinh, 3D_hoiquy_diesel_chinh]}
    do_tre: {tu: 0, den: 0, don_vi: ngày}
    tin_cay_chieu: vua
    tin_cay_muc_do: vua
    hien_nay: dung
    dung_khi:
      - Nhà nước công bố giá trần có tính cả thuế
      - thuế đổi vào lúc quỹ bình ổn không đổi mức
    gay_khi:
      - đổi thuế cùng lúc với quỹ bình ổn hoặc giá thế giới, như ngày 26/3/2026
      - doanh nghiệp được tự đặt giá
    bang_chung: [x51, x52, x53, x54, x55, x64, x34, x25, x26, x27, x31, x32, x33, x56, x57, x61, x62, x70, x72, x73, x74, x75, x76, x77]
giai_thich_khac:
  - Quỹ bình ổn kìm giá lúc tăng và giữ giá lại lúc giảm
  - Chi phí đưa hàng về cảng, ba tháng rà soát một lần
  - Chênh lệch giữa giá xăng dầu đã lọc và giá dầu thô
dieu_chung_minh_sai: "Brent đổi từ 20% mà giá trước thuế đi ngược chiều ở hơn một phần ba số đợt; hoặc hai kỳ chỉ đổi thuế mà giá đổi chưa tới một nửa mức thuế."
cau_hoi_mo:
  - Tỷ giá góp bao nhiêu?
  - Đầu 2026 dầu diesel tăng gấp hơn hai lần mức Brent gợi ý, có phải vì giá đã lọc tách khỏi dầu thô?
  - Dùng giá xăng dầu đã lọc trong thông báo của Bộ Công Thương thay cho Brent thì sai số giảm bao nhiêu?
  - Thuế nhập khẩu truyền vào giá bao nhiêu?
noi_toi: [vn-cpi, vn-chi-phi-dn-nho, vn-thep]
xem_lai_truoc: 2027-04-05
---

# Giá xăng dầu bán lẻ Việt Nam

Mã trong ngoặc vuông chỉ tới bằng chứng (x…) hoặc kết quả tính (1B…, 3B…). Mọi mức giá là **giá trần** Nhà nước công bố; cây xăng có thể bán thấp hơn. E5, E10 là xăng pha 5%, 10% cồn: phần lịch sử dùng E5, phần 2027 dùng E10.

## Vì sao giá đổi

Bình thường, mỗi thứ Năm Nhà nước tính lại giá trần [x01, x11]. Khi giá tính theo công thức tăng từ 15% hoặc giảm từ 10% thì chỉnh ngay [x13], gần nhất là thứ Ba 3/11/2026 [x63]; tháng 3/2026 có lúc đổi giá hai ngày liền [x56, x57].

Công thức lấy giá bình quân của xăng dầu đã lọc trên thế giới giữa hai kỳ [x04], đổi ra đồng theo tỷ giá [x58], rồi cộng chi phí đưa về cảng (ba tháng rà soát một lần [x07]), thuế và phần của quỹ bình ổn. Quỹ chi tiền để kìm giá, rồi thu thêm vào giá để bù lại [x15, x16]. Brent là dầu thô, chỉ đại diện gần đúng cho giá đã lọc.

## Lịch sử cho thấy gì

**Dầu lên dài, 5/2020 tới 6/2022.** Mỗi lít Brent đắt thêm 1.000 đồng thì mỗi lít E5 trước thuế đắt thêm khoảng 1.140 đồng [1C_e5_dot5]. Từ 2018, trong 11 đợt Brent đổi từ 20%, giá E5 trước thuế chưa lần nào đi ngược [1C_e5_trung_vi_tat_ca]. "Trước thuế" là đã bỏ thuế giá trị gia tăng, môi trường và tiêu thụ đặc biệt; vẫn còn thuế nhập khẩu và quỹ bình ổn.

**Hai đêm chỉ đổi thuế, năm 2026.** Ngày 1/7 thu lại thuế tiêu thụ đặc biệt: E5 tăng 1.426 đồng [x53]. Ngày 1/11 bỏ thuế này: E5 giảm 1.804 đồng [x54]. Diesel không chịu thuế này, cả hai lần đều đứng yên [x53, x64].

**Quỹ giữ giá lại, 26/11/2026.** Xăng thế giới giảm 9,29%, E5 chỉ giảm 185 đồng, vì quỹ nâng mức thu từ 200 lên 1.400 đồng/lít [x59, x68].

**Một lần không tách riêng thuế được, 26/3/2026.** E5 giảm 4.749 đồng khi thuế về 0. Nhưng cùng lúc quỹ ngừng chi 3.000 đồng/lít và giá thế giới giảm hơn 7% [x56, x57].

## Mức độ, và chắc tới đâu

**Brent: hướng tin vừa, mức độ tin thấp.** Nếu Brent tăng 10% rồi ở yên, giá bán lẻ tăng khoảng (trong ngoặc là sai số):

| Giá và thuế của | Xăng E5 | Dầu diesel |
|---|---|---|
| Năm 2025 | 6,5% (5,7–7,3%), 1.270 đồng/lít | 6,8% (5,6–8,0%) |
| Tháng 12/2026, thuế gần bằng 0 | 7,9% (6,9–8,9%), 1.400 đồng/lít | 6,3% (5,2–7,4%) |

Dòng trên là cách tính chính [1B_e5_pct_2025, 1B_e5_dong_2025, 1B_diesel_pct_2025], các cách khác cho 5,1–7,5%. Dòng dưới dùng giá Brent của Finhay, đã làm tròn [1B_e5_pct_12/2026, 1B_e5_dong_12/2026, 1B_diesel_pct_12/2026].

- *Bao lâu:* phần lớn tới sau một tuần [1D_e5_nhip7_tuan1]. Phần sau đó nhỏ hơn sai số; "0–6 tuần" là khoảng an toàn, không phải số đo.
- *Vì sao tin thấp:* quy luật tới cuối 2025 đoán hụt đầu 2026. Tới 4/6, E5 trước thuế tăng 7.736 đồng mà chỉ đoán được 5.865; diesel tăng 11.889 mà chỉ đoán được 6.366 [1B_e5_ngoaimau_rmse, 1B_diesel_ngoaimau_rmse].

**Tỷ giá: hướng tin rất thấp, mức độ để trống.** Mới có lời của chính nơi tính giá: tháng 12/2022, Bộ Công Thương nói tỷ giá giảm nên giá trong nước giảm [x58]. Phép đo quá thô: E5 ra 0 [2B_e5_chinh]; diesel ra 2,08, nhưng phải từ 2,54 nó mới thấy chắc [2B_diesel_chinh]. Chỉ nhân theo công thức thì tỷ giá tăng 1%, E5 tăng cỡ 0,8% [2A_e5_pct_2025].

**Thuế: hướng tin vừa, mức độ tin vừa.** Năm lần chỉ đổi thuế (1/1/2023, 1/7/2025, 1/7 và 1/11/2026, 1/1/2027), giá đổi bằng 92–100% mức chúng tôi tự tính [3B_2023-01-01_e5, 3B_2025-07-01_e5, 3B_2026-07-01_e5, 3B_2026-11-01_e5, 3B_2027-01-01_e5]. Hai lần năm 2026 dưới 100%, có lẽ vì chúng tôi tính mức thuế hơi cao: lần 1/11, theo số Bộ thì khớp từng đồng [x55].

- Mới có hai cách đo; cách thứ hai gộp mọi kỳ tới 2025, cho 79–102%, riêng diesel rất không chắc [3D_hoiquy_diesel_chinh, 3D_hoiquy_e5_chinh]. Thêm năm 2026 thì ra 34–139%, vì ngày 26/3 nhiều thứ đổi cùng lúc [3D_hoiquy_diesel_ca2026, 3D_hoiquy_ron95_ca2026].
- Chưa chấm "cao" vì mọi số đều từ cơ quan tính giá trần, và mới lần 1/1/2027 là được đoán trước thật sự.

**Nghiên cứu nói khác** (mới đọc tóm tắt, chưa xác nhận): quỹ bình ổn không giúp giá bớt biến động [x19]; chuyện "tăng nhanh, giảm chậm" chưa ngã ngũ, có nguồn nói đúng [x40], có nguồn nói ngược lại [x39].

## Khi nào thẻ này gãy hoặc sai

Quan hệ yếu đi khi quỹ hoạt động mạnh, hoặc khi giá xăng dầu đã lọc tách khỏi Brent. Có dự thảo nghị định cho doanh nghiệp tự đặt giá [x18]; được ký thì phải đo lại độ trễ.

Thẻ sai nếu Brent đổi từ 20% mà giá trước thuế đi ngược ở hơn một phần ba số đợt, hoặc hai lần chỉ đổi thuế mà giá đổi chưa tới nửa mức thuế.

## Mốc vừa qua: 1/1/2027

Chính phủ ký Nghị quyết 54 ngày 31/12/2026, theo phương án 1 mà Bộ Tài chính đề xuất [x61]. Thuế giá trị gia tăng 10% trở lại [x74]; thuế môi trường và nhập khẩu vẫn bằng 0 tới hết 31/3/2027 [x72, x73].

| Giá trần, đồng một lít | Xăng E10 | Dầu diesel |
|---|---|---|
| Chiều 31/12 [x77] | 18.904 | 21.512 |
| Từ 0 giờ ngày 1/1 [x75, x76] | 20.795, tăng 1.891 | 23.664, tăng 2.152 |

**Thẻ này đoán đúng tới đâu.** Ngày 25/12, thẻ ghi trước mức tăng 1.863 đồng cho E10 và 2.235 đồng cho diesel. Giá thật lệch 28 và 83 đồng [3B_2027-01-01_e10_so_du_doan, 3B_2027-01-01_diesel_so_du_doan], vì trong tuần đó giá thế giới có đổi. Chia mức tăng thật cho 10% giá trước thuế thì ra đúng 1,00 ở cả hai loại [3B_2027-01-01_e10, 3B_2027-01-01_diesel]: thuế vào trọn giá trần. Mức tin chưa nâng, vì số vẫn từ chính cơ quan tính giá.

**Mốc sau: 1/4/2027.** Nếu không có văn bản mới, thuế môi trường, nhập khẩu và tiêu thụ đặc biệt cùng trở lại [x26]. Với giá thế giới như cuối tháng 12, mỗi lít E10 đắt thêm khoảng 5.290 đồng nữa, nhiều nhất 6.930; diesel 2.200, nhiều nhất 3.670 [3A_2027_04_e10, 3A_2027_04_e10_nhap_khau_toi_da, 3A_2027_04_diesel, 3A_2027_04_diesel_nhap_khau_toi_da]. "Nhiều nhất" là khi thu lại trọn thuế nhập khẩu, chưa kể cước và phụ phí. Trong năm 2026 các nghị quyết loại này thường ký đúng ngày cuối [x66], nên có thể tối 31/3 mới biết.

## Dùng vào việc gì

- **Gia đình:** mỗi tháng dùng 40 lít E10 thì từ 1/1 tốn thêm khoảng 76.000 đồng. Từ 1/4, nếu không có văn bản mới, thêm khoảng 212.000 đồng nữa mỗi tháng.
- **Kinh doanh nhỏ:** tính sẵn giá thành cho cả trường hợp thuế trở lại từ 1/4 trước khi ký báo giá dài ngày. Trước 2026, diesel theo Brent lúc lên mạnh hơn lúc xuống; xăng thì chưa rõ [1B_diesel_len_tru_xuong, 1B_e5_len_tru_xuong].
- **Nhà đầu tư:** đọc tin dầu thô, nhớ còn ba lớp ở giữa: giá xăng dầu đã lọc, thuế, quỹ. Thẻ này không nói gì về giá cổ phiếu.

## Còn chưa biết

Tỷ giá, cú nhảy của diesel đầu 2026 và thuế nhập khẩu đều chưa đo được. Phép đo ở thẻ này mới dùng Brent hằng ngày tới 8/6/2026 (thẻ gia-brent đã có số mới, chưa tính lại); từ đó chỉ kiểm được chiều qua giá xăng dầu đã lọc trong thông báo của Bộ. Phần lớn giá từng kỳ lấy từ kết quả tìm kiếm; mở 12 thông báo gốc thì 33/34 mức khớp.
