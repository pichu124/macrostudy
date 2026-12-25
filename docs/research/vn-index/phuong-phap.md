# Cách đo thẻ 10 (vn-index-dinh-gia), ghi trước khi tính

Viết xong và lấy SHA-256 trước phép ước lượng đầu tiên. Làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Chuỗi năm của Ngân hàng Thế giới cho Việt Nam: vốn hóa/GDP 2008–2025 và mức tăng giảm chỉ số S&P (USD) 2007–2025. Đã nhìn bằng mắt, nên phần chỉ có Việt Nam KHÔNG phải phép thử mù.
- Lãi suất tiền gửi cuối năm 1997–2023 (nhóm lãi suất đã lấy) và sáu đợt lãi suất đổi từ 2 điểm của họ.
- Các mức P/E báo chí nêu: khoảng 14,65–16,4 (đầu 2021), 17,2 (đầu 2022), 14,7 (4/2022), 12–13 (6/2022), 13 (11/2023), 13 (3/2025), dự phóng 12,2 và 9,5 không tính Vingroup (8/2026), 10,3 (cuối 11/2026, chỉ thấy tóm tắt).
- Các con số nước ngoài: Fed 2002 (−12% P/E mỗi điểm lãi suất dài hạn), Fed 2004 (0,25 điểm ↔ khoảng 1% giá), IMF 2024 (1 điểm ↔ −0,8%, tan trong vài ngày).
- Chưa chạy hồi quy nào; chưa thấy số nhiều nước; chưa nhìn chuỗi VN-Index tháng của IMF ngoài ngày đầu, ngày cuối.

## Câu hỏi
1. Lãi suất tiền gửi tăng 1 điểm thì giá cổ phiếu (và P/E nếu có) đổi bao nhiêu %?
2. Giá đổi vì lợi nhuận hay vì người mua trả đắt, rẻ hơn: Δln(giá) = Δln(P/E) + Δln(lợi nhuận mỗi cổ phần).

**Nói trước về giới hạn:** không có chuỗi P/E công khai cho Việt Nam. Các phép đo dưới đây đo GIÁ, không đo P/E. Giá gồm cả phần lợi nhuận đổi. Vì vậy chỉ điền `muc_do` nếu gom được ít nhất 20 mốc P/E từ nguồn công khai đã mở, cùng một cách tính, và sai số của cách chính không chứa 0. Không đạt thì để trống.

## Dữ liệu
- VN-Index cuối tháng: IMF IFS `M.VN.FPE_EOP_IX` qua DBnomics, 12/2000–4/2017. Lãi suất tiền gửi: IFS `M.VN.FIDR_PA` tới 12/2023 (cùng tệp với nhóm lãi suất).
- Năm, nhiều nước: World Bank `CM.MKT.INDX.ZG`, `CM.MKT.LCAP.GD.ZS`, `FR.INR.DPST`, `NY.GDP.MKTP.KD.ZG`, `FP.CPI.TOTL.ZG`.
- Mốc giá, vốn hóa: Cục Thống kê. Mốc P/E, lợi nhuận: báo Thanh Niên dẫn công ty chứng khoán, HOSE.
- Kết nối (chỉ để trên máy tạm, `dung_ket_noi: true`): VN-Index của Finhay, 2017–12/2026.

## Các cách đo
- **10A (chính, Việt Nam, tháng):** Δ12 tháng của ln(chỉ số) theo Δ12 tháng của lãi suất gửi. Newey–West 12 tháng. Kiểm thêm: Δ3, Δ6 tháng; bỏ 2006–2009; thêm lạm phát 12 tháng.
- **10B (Việt Nam, năm):** ln(1+mức đổi chỉ số S&P, USD) theo đổi lãi suất gửi bình quân năm.
- **10C (nhiều nước, năm):** cùng vế trái như 10B, có cố định nước và năm, sai số gộp theo nước. Loại nước-năm lạm phát từ 40% hoặc lãi suất đổi quá 10 điểm; nước cần ít nhất 8 năm. Kiểm thêm: vế trái là Δln(vốn hóa/GDP); lãi suất năm trước; thêm tăng trưởng GDP; riêng nước thu nhập trung bình không làm được thì thôi.
- **10D (từng đợt):** sáu đợt lãi suất gửi đổi từ 2 điểm trở lên của nhóm lãi suất; đợt nào giá cổ phiếu đi ngược chiều lãi suất? Đợt sau 4/2017 dùng chỉ số World Bank hoặc Cục Thống kê.
- **10E (kể, không ước lượng):** bảng mốc P/E công khai cạnh lãi suất; tách giá thành phần P/E và phần lợi nhuận giữa hai mốc.
- **10K (kết nối):** lặp 10A với chỉ số Finhay nối dài tới 12/2023, và tách giá 2025–2026.

## Phép thử phải ra số không
- **Z1:** đổi lãi suất gửi Việt Nam không được "giải thích" chỉ số trung bình của các nước khác cùng năm.
- **Z2:** trong 10C, xáo ngẫu nhiên lãi suất giữa các nước trong cùng năm, 500 lần: trung bình phải quanh 0; hệ số thật phải nằm ngoài 95% của các lần xáo.
- **Z3 (cảnh báo, không phải phép thử cứng):** đổi lãi suất của 12 tháng SAU. Khác 0 thì có thể thị trường đoán trước, hoặc thứ khác (lạm phát) kéo cả hai.

## Thế nào là sai
- **Lãi suất → định giá:** 10A và 10C đều ≥ 0; hoặc từ hai phần ba số đợt ở 10D giá đi cùng chiều lãi suất.
- Hệ số âm nhưng khoảng 95% chứa 0: nói "chưa thấy rõ". Hai trong ba cách 10A, 10B, 10C chứa 0 thì hướng không được lên bậc nhờ phép đo này.
- **Lợi nhuận kỳ vọng → định giá:** không có số kỳ vọng công khai theo thời gian, nên không đo; chỉ dựa vào nghiên cứu và mốc. Lợi nhuận ĐÃ đạt tăng làm P/E tính ngược giảm theo số học; không được coi đó là bằng chứng ngược.
