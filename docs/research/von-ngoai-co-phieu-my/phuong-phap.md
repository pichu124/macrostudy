# Cách đo thẻ 20 (vn-von-ngoai) và 21 (us-co-phieu), ghi trước khi tính

Lấy SHA-256 trước phép ước lượng đầu tiên. Làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## Đã thấy gì trước
- Vốn gián tiếp ròng của Việt Nam theo năm, 2005–2025 (World Bank): biết 2007, 2018–2019 vào nhiều, 2024–2025 ra nhiều. Vài quý 2024 của IMF. Vì vậy phần riêng Việt Nam không phải phép thử mù.
- Bảng mua bán theo ngày của khối ngoại trên HOSE từ Finhay (5–12/2021 và 12/2025–12/2026), đã lướt qua bằng mắt, chưa cộng, chưa tính tương quan. Các con số bán ròng 2024–2026 báo nêu.
- S&P 500, lợi nhuận, lãi suất 10 năm của Mỹ từng tháng từ 7/2024 tới 12/2026: biết năm 2026 lợi nhuận tăng nhanh hơn giá và lãi suất tăng. Kết quả cũ của Fed: Sharpe (−12% P/E mỗi điểm), Bernanke–Kuttner, Smolyansky.
- Chưa thấy số vốn cổ phiếu từng quý của các nước khác; chưa chạy hồi quy nào.

## Thẻ 20
Câu hỏi: lãi suất Mỹ và USD tăng thì vốn ngoại vào chứng khoán Việt Nam có giảm không; nâng hạng có kéo tiền vào không; khối ngoại bán thì chỉ số có giảm không.
Dữ liệu: IMF BOP theo quý qua DBnomics (vốn gián tiếp nợ phải trả BFPL cho Việt Nam, gồm cả trái phiếu; vốn cổ phần BFPLE cho nước khác); GDP USD theo năm World Bank; lãi suất Fed theo quý (FRB/US); chỉ số USD rộng (Fed).
- **20A (chính):** vốn vào Việt Nam theo quý, % GDP năm, theo mức đổi 4 quý của lãi suất Fed và của ln(USD), 2007–2024, Newey–West 4. Kiểm: từng biến một; bỏ 2007–2008; từ 2010; riêng vốn cổ phần 2006–2014.
- **20B:** nhiều nước mới nổi có từ 60 quý, vốn cổ phần % GDP, cố định nước, sai số gộp theo quý; cắt 1% hai đầu.
- **20C:** vốn vào Việt Nam theo trung bình sáu nước (TH, ID, PH, MY, IN, KR).
- **20D (kể, không chấm như phép thử):** Ả Rập Xê Út và Kuwait trước và sau khi vào chỉ số thị trường mới nổi (ngày lấy từ IMF), trừ trung bình các nước còn lại cùng quý.
- **20E (kết nối, không dùng để chấm):** tổng bán ròng theo tháng; tương quan bán ròng với mức đổi VN-Index cùng ngày và ngày sau; tỷ trọng khối ngoại trong khối lượng.
Phép thử phải ra số không: mức đổi Fed và USD của 4 quý SAU; dịch vòng chuỗi vốn theo mọi độ lệch từ 8 quý, hệ số thật phải ngoài 95%.
Sai nếu: 20A và 20B đều cho hệ số Fed hoặc USD ≥ 0 (từng biến chấm riêng). Khoảng 95% chứa 0 thì nói "chưa thấy rõ". Mức độ chỉ ghi khi 20A không chứa 0, qua hai phép thử, và ba cách cùng dấu.

## Thẻ 21
Câu hỏi: lãi suất dài hạn tăng 1 điểm thì giá cổ phiếu Mỹ đổi bao nhiêu; lợi nhuận tăng 10% thì giá đổi bao nhiêu.
Dữ liệu: tệp datasets/s-and-p-500 (dựa trên Shiller): giá bình quân tháng, lợi nhuận 12 tháng đã qua, CPI, lãi suất 10 năm. Từ 1960 tới 9/2026.
- **21A (chính):** Δ12 tháng ln(giá) theo Δ12 lãi suất 10 năm và Δ12 ln(lợi nhuận), Newey–West 12. Kiểm: từng thời kỳ 1960–1999, 2000–2020, 2021–2026; lãi suất thực (trừ CPI 12 tháng); bỏ 2008–2010; vế trái ln(giá/lợi nhuận bình quân 10 năm).
- **21B:** đổi 5 năm và 10 năm của ln(giá thực) theo ln(lợi nhuận thực), 1960–2026, và cả 1881–2026; thêm lợi nhuận 12 tháng SAU (giá thường đi trước).
- **21C (kể):** tách mức đổi giá năm 2026 thành phần lợi nhuận và phần P/E.
- **21D:** Δ3 tháng VN-Index (IMF, 12/2000–4/2017) theo Δ3 tháng S&P 500; kiểm bỏ 2007–2009. Finhay 2017–2026 chỉ để kể.
Phép thử phải ra số không: mức đổi lãi suất 12 tháng SAU; dịch vòng chuỗi lãi suất từ 24 tháng, và chuỗi lợi nhuận, hệ số thật phải ngoài 95%.
Sai nếu: 21A cho hệ số lãi suất ≥ 0, hoặc đổi dấu ở từ một thời kỳ dài (trên 15 năm) — khi đó hướng không lên bậc và mức độ để trống. Lợi nhuận sai nếu 21A và 21B 10 năm đều ≤ 0.
