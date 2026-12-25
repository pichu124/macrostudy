---
id: vn-cpi
ket_qua: CPI Việt Nam
quan_he:
  - nguyen_nhan: Giá xăng dầu bán lẻ
    chieu: "+"
    muc_do: {thap: 0.36, cao: 0.45, don_vi: "điểm % CPI / +10% giá xăng dầu, ngay trong tháng", cach_tinh: [4A_2020_2025, 4B_nso_036, 4B2_8_2020_10_2025_gia_tran, 4B2_tu_11_2025_F, 4C_chinh_den_thang0, 4D_thang0, 4E_trung_vi_tat_ca]}
    do_tre: {tu: 0, den: 1, don_vi: tháng}
    tin_cay_chieu: vua
    tin_cay_muc_do: thap
    hien_nay: dung
    dung_khi:
      - tính bằng giá xăng dầu gộp mà Cục Thống kê nêu, không phải riêng xăng hay dầu thô
      - dùng đúng đầu khoảng cho rổ hàng, rổ cũ tới 10/2025 là 0,36, rổ mới đo được 0,39–0,47
    gay_khi:
      - Cục Thống kê đổi rổ hàng hoặc quyền số
      - giá đổi vài ngày một lần, ngày đi lấy giá làm lệch số tháng, như tháng 3 và 4/2026
      - cùng tháng có cú đổi khác như viện phí, điện, gas, bão lũ
    bang_chung: [c01, c04, c63, c67, c08, c09, c68, c69, c05, c07, c60, c61, c12, c65, c15, c38, c50, c55, c56, c75, c76]
  - nguyen_nhan: Giá thực phẩm (thịt, cá, rau)
    chieu: "+"
    muc_do: {thap: 2.1, cao: 2.2, don_vi: "điểm % CPI / +10% giá thực phẩm, tính thẳng từ tỷ trọng trong rổ", cach_tinh: [S_thuc_pham_thap, S_thuc_pham_cao]}
    do_tre: {tu: 0, den: 0, don_vi: tháng}
    tin_cay_chieu: vua
    tin_cay_muc_do: vua
    hien_nay: dung
    dung_khi:
      - tính riêng phần thực phẩm góp vào CPI, không tính phần lan sang quán ăn
    gay_khi:
      - Cục Thống kê đổi rổ hàng hoặc quyền số
      - nhóm khác đổi giá ngược lại cùng tháng, nên CPI chung không đi theo
    bang_chung: [c79, c80]
giai_thich_khac:
  - Giá ăn uống ngoài và lương thực
  - Tiền thuê nhà, vật liệu xây dựng, điện và gas
  - Quyết định hành chính như viện phí, học phí, thuế giá trị gia tăng
  - Nền so sánh của năm trước cao hay thấp
dieu_chung_minh_sai: "Tính trên toàn bộ số liệu, sau khi trừ mùa vụ và Tết: tác động cộng ba tháng bằng 0 hoặc âm; hoặc ở từ hai cách tính, cả khoảng sai số nằm dưới 0,36 điểm, mức tính thẳng từ tỷ trọng xăng dầu trong rổ. Phép đo hỏng nếu nhóm giáo dục hay viễn thông nhúc nhích rõ ngay cùng tháng (p dưới 0,05)."
cau_hoi_mo:
  - Xăng dầu lan sang giá khác bao nhiêu? Phép đo hiện nay quá thô để thấy.
  - Vì sao tính cộng dồn ba tháng lại yếu hơn trong tháng khi chỉ dùng số từ 8/2020? Có thể do giá ăn uống biến động riêng.
  - Vì sao Bộ Tài chính ước tác động của thuế 2027 lên CPI thấp hơn phép tính ở đây?
  - Cước xe tăng rồi thì bao lâu mới giảm lại? Cần lúc cả diesel cùng giảm mạnh.
noi_toi: [vn-chi-tieu-dich-vu, vn-ban-le]
xem_lai_truoc: 2027-02-15
---

# CPI Việt Nam

CPI đo giá của một rổ hàng mà gia đình hay mua. "CPI tăng 3%" nghĩa là cả rổ đắt hơn 3%. Từ 3% lên 4% là thêm một **điểm phần trăm**, dưới đây viết tắt là "điểm". Mã trong ngoặc vuông chỉ tới bằng chứng (c…, x…) hoặc kết quả tính (4C…, 5_…).

## Vì sao xăng dầu kéo CPI

**Đường thẳng:** xăng dầu nằm ngay trong rổ. Cục Thống kê từng tính: xăng dầu tăng 10% thì CPI tăng 0,36 điểm [c01]. Với rổ mới từ 11/2025, đo được từ 0,39 tới 0,47, mới có 13 tháng [4B2_tu_11_2025_gia_tran, 4B2_tu_11_2025_F_yoy].

**Thực phẩm còn nặng hơn xăng dầu.** Thịt, cá, rau tăng 10% thì CPI thêm khoảng 2,1–2,2 điểm, chỉ vì chiếm phần lớn trong rổ. Tháng 11/2026 thực phẩm giảm 1,19%, kéo CPI xuống 0,26 điểm [c79]. Vì sao giá thực phẩm đổi thì xem thẻ vn-gia-thuc-pham.

**Đường vòng:** xe chở hàng, xe khách, quán ăn tốn thêm tiền xăng, có thể tăng giá theo. Chưa đo được.

## Lịch sử cho thấy gì

**Tháng 3/2026, xăng tăng.** Trong một tháng xăng tăng 29,72%, dầu diesel tăng 57,03%. CPI tăng 1,23%; riêng nhóm giao thông đã góp 1,28 điểm, nghĩa là các nhóm khác cộng lại hơi giảm [c04]. Giá giao thông công cộng tăng 6,53%; Cục Thống kê nói do giá xăng dầu lan sang chi phí vận tải [c05]. Mức tăng rất lệch: vé máy bay 23,19%, taxi 1,77% [c67].

**Tháng 11/2026, xăng giảm.** Xăng giảm 21,5%, nhóm giao thông kéo CPI xuống 1,05 điểm trong mức giảm chung 1,41% [c08]. Taxi chỉ giảm 1,52%, xe khách 0,16% [c09]. Nhưng diesel cũng chỉ giảm 5,7% [c68], nên chưa biết giá dịch vụ có xuống chậm không.

**Năm 2025, xăng rẻ mà CPI vẫn tăng.** Xăng giảm 8,53%, CPI cả năm vẫn tăng 3,31% [c15]. Xăng dầu là một nguyên nhân, không phải tất cả.

## Chắc tới đâu

**Hướng: tin vừa.** Tính trung bình qua 100 tháng (8/2018–11/2026), tháng nào xăng dầu tăng thì CPI thường cao hơn [4C_chinh_den_thang0]. Chúng tôi thử cả những câu phải ra số không. Xăng dầu tháng sau có đẩy CPI tháng này không? Không [4_gia_F_thang_sau_2026-11]. Giá viễn thông có tăng theo xăng không? Không [4_nhom_buu_chinh_vien_thong]. Riêng giá giáo dục hơi ngược chiều, suýt không qua, chưa rõ vì sao [4_nhom_giao_duc].

**Mức độ: tin thấp.** Xăng dầu tăng 10% thì CPI tháng đó thêm 0,36 tới 0,45 điểm, theo bảy phép tính, hầu hết dùng số của cùng một cơ quan nên không độc lập. Cách chính cho 0,39, sai số từ 0,27 tới 0,51 [4C_chinh_den_thang0]; chỉ lấy 8/2020–12/2025 thì còn 0,23 [4C_8_2020_12_2025_thang0]. Cộng cả ba tháng sau thì lung lay hơn: 0,37 với cả bộ số [4C_chinh_3thang], chỉ 0,18 và có thể bằng 0 nếu lấy từ 8/2020 [4C_vung_tu_8_2020].

**Lan sang giá khác: chưa thấy rõ.** Cục Thống kê nói có, nhưng không đo [c05]. Phép đo ở đây thô, lan dưới 0,3 điểm thì không thấy [4V2_khong_xang_w359_2026-11_tre3]. Chỉ lấy số từ 2021 thì ra số âm, khoảng −0,2 tới −0,3, gần đủ rõ để tin là xăng đắt làm giá khác rẻ đi [4V2_loi_2_2021_12_2025_tre3, 4V2_loi_2_2021_11_2026_tre3]. Khó có thật; có lẽ giá ăn uống biến động riêng làm lệch phép đo [4_nhom_an_uong]. Ở 27 nước giàu, dầu tăng 10% thì phần lan gần 0,15%, tới dần trong khoảng hai năm [c55].

**Nghiên cứu nói khác** (mới đọc tóm tắt, chưa xác nhận): hai bài thấy khi dầu thô đắt lên vì thiếu nguồn cung, lạm phát Việt Nam ít bị ảnh hưởng hoặc không rõ [c31, c32]. Nhưng hai bài đó đo dầu thô, và ít nhất một bài phần lớn là thời Nhà nước giữ giá xăng. Một bài đo giá bán lẻ (2004–2013), như thẻ này, thì thấy tác động rõ, ngay và trong vài tháng sau [c73].

## Khi nào thẻ này gãy hoặc sai

Con số không dùng được khi rổ hàng đổi, hoặc cùng tháng có cú đổi giá khác. Tháng 4/2026 xăng đã giảm mà CPI vẫn tăng 0,84%, hơn một nửa là do gas tăng 35,3% [c60].

Thẻ sai nếu tính trên toàn bộ số liệu, sau khi trừ mùa vụ và Tết, tác động cộng ba tháng bằng 0 hoặc âm; hoặc ở từ hai cách tính, cả khoảng sai số nằm dưới 0,36 điểm. Phép đo hỏng nếu giá giáo dục hay viễn thông đổi rõ ngay cùng tháng.

## Mốc sắp tới

Phần lớn ưu đãi thuế xăng dầu hết hạn 31/12/2026 [x25]. Nếu giá thế giới đứng yên từ 24/12, CPI tháng 1/2027 chịu thêm:

- **không có gì được ký:** khoảng 1,3 điểm (1,1–1,4), hoặc 1,7 (1,4–1,8) nếu thu lại trọn thuế nhập khẩu [5_2027_het_han, 5_2027_het_han_cong_nhap_khau_toi_da];
- **phương án 1, đề xuất, Bộ Tài chính kiến nghị chọn, thu lại thuế giá trị gia tăng:** khoảng 0,4 điểm [5_2027_phuong_an_1]; Bộ ước 0,25 [x61];
- **phương án 2, đề xuất, như trên và 1.000 đồng thuế môi trường:** khoảng 0,7 điểm [5_2027_phuong_an_2]; Bộ ước 0,33 [x62].

Báo không nói số của Bộ là cho một tháng hay bình quân cả năm. Số ở đây dùng tỷ trọng xăng dầu 4,53%, theo Bộ Tài chính tại họp báo Chính phủ ngày 4/11/2026 [c03]. Cũng từ 1/1, nhiều hàng khác trở lại thuế giá trị gia tăng 10% [c59], nên CPI tháng 1 không chỉ nói về xăng. Mốc sau là 31/3/2027, xem thẻ vn-gia-xang.

## Dùng vào việc gì

- **Gia đình:** CPI giảm không có nghĩa mọi thứ rẻ lại. Tháng 11/2026 CPI giảm, nhưng cả rổ vẫn đắt hơn cuối 2025 là 2,94% [c64].
- **Kinh doanh nhỏ:** có bếp ăn, như trường mầm non, thì để ý gas: tháng 11/2026 gas và chất đốt khác đắt hơn cuối 2025 tới 49% [c75], còn thực phẩm rẻ hơn 0,68% [c76]. Cước chở hàng chưa có số đo.
- **Nhà đầu tư:** trước khi gọi một tháng CPI cao là lạm phát lan rộng, tách phần xăng dầu ra. Ước chừng: giá xăng dầu gộp (không lấy riêng xăng) đổi 10% thì CPI đổi 0,39 tới 0,47 điểm. Thẻ này không nói lãi suất hay giá tài sản sẽ đi đâu.

## Còn chưa biết

Phần lan sang giá khác lớn bao nhiêu, và cước xe tăng rồi thì bao lâu mới xuống.
