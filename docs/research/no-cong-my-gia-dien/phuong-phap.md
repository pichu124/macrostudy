# Cách đo, ghi trước khi tính

Hai thẻ: 34 "Lãi suất dài hạn của Mỹ" và 35 "Giá điện bán lẻ Việt Nam". Viết xong và lấy mã SHA-256 trước phép ước lượng đầu tiên. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước khi viết

Không phải phép thử mù. Trước khi viết tôi đã:

- nhìn lãi 10 năm và phần bù kỳ hạn của mô hình Kim–Wright ở nhiều ngày năm 2026 (27/2, 5/10, 18/12…), và biết lãi 10 năm gần như không đổi từ tháng 9;
- đọc các nghiên cứu của Fed về nợ công (tháng 5/2026), về đợt 2023, về danh mục Fed; biết hầu hết các con số họ công bố;
- thấy các mức giá điện và giá thành điện 2018–2023, và câu của Cục Thống kê về phần điện góp vào CPI năm 2024, 2025.

Chưa chạy: hồi quy quanh ngày họp Fed, phép đếm các chu kỳ tăng lãi suất, phép tách từng đợt, phép tính tiền điện theo biểu cũ và mới.

## 1. Thẻ 34

**Dữ liệu.** `du-lieu/lai_my_ngay.csv` (lãi 2 năm, 10 năm; Fed H.15, chép từ nhóm fed), `ngay_hop_fed.csv` (chép từ nhóm fed), `kim_wright.csv` (Fed), `fed_doi_lai.csv` (Fed, trang openmarket), `no_cong_my.csv` (IMF WEO 4/2025 qua DBnomics), `uoc_luong_no.csv` (các số đã công bố, chép từ bài).

- **34A. Đường đi lãi suất Fed.** Ngày Fed họp xong, lãi 2 năm nhúc nhích vì người ta đoán lại Fed. Hồi quy thay đổi lãi 10 năm theo thay đổi lãi 2 năm trong ngày đó (cuối ngày họp trừ cuối ngày giao dịch trước). Cách chính: mọi cuộc họp có trong tệp. Cách phụ: bỏ 2009–2015 (lãi gần 0); từ 2022; bỏ 5 ngày lãi 2 năm đổi mạnh nhất. Khoảng 95%: rút lại ngẫu nhiên các cuộc họp 10.000 lần.
- **34A giả (phải ra số không).** Thay đổi lãi 10 năm của ngày giao dịch thứ hai TRƯỚC ngày họp, theo thay đổi lãi 2 năm của ngày họp.
- **34B. Hiện nay.** Các cuộc họp từ 6/2026: lấy những lần lãi 2 năm đổi từ 0,03 điểm; lãi 10 năm có đi cùng chiều không?
- **34C. Chu kỳ.** Bốn đợt Fed tăng lãi suất từ 2004: lãi 10 năm đổi bao nhiêu từ cuối ngày trước lần tăng đầu tới cuối ngày của lần tăng cuối (đợt 2026: tới ngày mới nhất). Đếm, không hồi quy.
- **34D. Tách đợt.** Kim–Wright: thay đổi lãi 10 năm = phần kỳ vọng lãi ngắn hạn + phần bù kỳ hạn. Các đợt: 26/7–19/10/2023; 31/12/2025–18/12/2026; 27/2–5/10/2026; 5/10–18/12/2026; 3/4–11/4/2025.
- **34E. Nợ công.** Không tự ước lượng nhân quả. Gom các ước lượng đã công bố về cùng một đại lượng (điểm cơ bản của lãi dài hạn cho mỗi 1 điểm % nợ/GDP). Kể thêm: nợ/GDP và lãi 10 năm bình quân năm 2001, 2007, 2020, 2024.

**Thế nào là sai.** 34A: khoảng 95% của cách chính chứa 0, hoặc một cách phụ ra số âm. 34A giả: khoảng 95% không chứa 0 thì phải nói và không được lên bậc. 34E: có ước lượng đã công bố ra số âm hoặc bằng 0.

## 2. Thẻ 35

**Dữ liệu.** `gia_dien.csv` (từng lần đổi giá), `gia_thanh.csv` (Bộ Công Thương), `bieu_gia.csv` (QĐ 1279/QĐ-BCT và QĐ 2892/QĐ-BCT), `cpi_dien.csv` (Cục Thống kê).

- **35A.** % đổi và số tháng giữa hai lần đổi. Phép trừ, phép chia.
- **35B. Chi phí.** Giá thành và giá bán thực hiện 2018–2023: chênh từng năm; mức tăng cộng dồn. Phép thử: năm nào giá thành tăng từ 2% thì trong 24 tháng sau cuối năm đó giá niêm yết có tăng không; năm giá thành giảm thì giá có đứng hoặc giảm không. Ít điểm nên chỉ đếm, không hồi quy, không ghi mức độ.
- **35C. CPI.** Phần góp vào CPI chia cho % tăng của giá điện sinh hoạt, từ các kỳ Cục Thống kê nêu cả hai số. Nhân với 2%.
- **35D. Tiền điện.** Cùng số kWh, biểu cũ và biểu mới, chưa thuế: hộ 100, 200, 350, 500, 800 kWh; quán (giá kinh doanh dưới 6 kV/hạ áp, giờ bình thường) và trường mầm non 1.000 kWh.
- **35E. Thuế.** Thuế giá trị gia tăng từ 8% về 10% đổi số tiền trả bao nhiêu %, gộp với giá giảm 2%.

**Thế nào là sai.** 35B: có từ hai năm giá thành tăng từ 2% mà 24 tháng sau giá không tăng.
