# Cách đo, ghi trước khi tính (thẻ 16 `vn-gia-vang`, thẻ 17 `usd-tu-do`)

Viết ngày 25/12/2026, trước phép ước lượng đầu tiên. Sau đó không sửa; làm khác thì ghi ở `phuong-phap-ghi-them.md`.

## 0. Đã thấy gì trước khi viết
- Vài bài báo cuối 2026: vàng miếng cao hơn thế giới 19–21 triệu đồng/lượng; 6/2026 là 14,75; 10/2026 khoảng 15–17; 11/2025 là 21. Tiêu đề bài báo tháng 4–5/2024 nói phần chênh KHÔNG hẹp lại sau đấu thầu. Vậy đợt đấu thầu 2024 không còn là phép thử mù.
- USD tự do cao hơn ngân hàng 6,5% ngày 8/11/2025 và 0,2% ngày 9/12/2026. Hai số này gợi ý vàng và USD tự do KHÔNG luôn đi cùng (cuối 2026 vàng vẫn chênh lớn mà USD thì không).
- Chuỗi SJC theo ngày 12/2025–12/2026 của Finhay (chỉ kể, không dùng để chấm).
- Chưa thấy: chuỗi tháng nào của hai phần chênh, chưa chạy hồi quy nào.

## 1. Định nghĩa
- Giá thế giới đổi ra đồng/lượng = USD/ounce × 37,5/31,1035 × tỷ giá. Tỷ giá chính: giá bán USD của ngân hàng trong bài cùng ngày hoặc cùng tháng; thiếu thì bình quân tháng trong `kho/tygia/du-lieu/thang.csv`. KHÔNG cộng thuế nhập khẩu, thuế khác, phí, công dập.
- **Phần chênh vàng P** (%) = giá SJC bán cho khách / giá thế giới quy đổi − 1. Dùng % là chính, vì tính bằng triệu đồng thì giá vàng lên là số tự phình.
- **Phần chênh nhẫn** Pn: như trên với nhẫn trơn 4 số 9 của SJC (hoặc hãng lớn được nêu trong bài).
- **Phần chênh USD U** (%) = giá USD tự do bán ra / giá bán của ngân hàng (ưu tiên Vietcombank) − 1.
- Nguồn: bài giá vàng, giá USD hằng ngày của Thanh Niên, tìm qua mục lục công khai, 10/2011–12/2026. Mỗi tháng lấy vài bài, đọc số bằng chương trình, lấy trung vị trong tháng. Số đọc máy được soi lại: giá SJC, giá thế giới phải nằm trong khoảng ±12% của giá vàng tháng (datasets/gold-prices) và của tháng kề; P phải khớp trong 2 triệu đồng/lượng với phần chênh bài báo tự nêu, nếu có. Lệch thì mở bài ra đọc bằng mắt; không sửa được thì bỏ và ghi lại.

## 2. Câu hỏi và cách đo
**Q1. Nguồn cung vàng miếng bị siết hay nới → P.** Đếm từng đợt, bình quân P ba tháng trước so ba tháng sau (bỏ tháng xảy ra). Danh sách khóa trước:
1. 25/5/2012 Nghị định 24 có hiệu lực, siết → chờ P rộng ra
2. 28/3/2013 bắt đầu đấu thầu bán vàng, nới → chờ P hẹp lại
3. cuối 2013 ngừng đấu thầu, siết → chờ P rộng ra
4. 22/4/2024 đấu thầu lại, nới ít → chờ hẹp
5. 3/6/2024 bán thẳng qua bốn ngân hàng và SJC, nới nhiều → chờ hẹp
6. 10/10/2025 Nghị định 232 có hiệu lực, bỏ độc quyền trên giấy nhưng chưa cấp phép nhập → chờ KHÔNG đổi nếu cái quyết định là vàng thật tới tay người mua
So nơi không bị: thay đổi của Pn cùng cửa sổ (nhẫn không do Nhà nước độc quyền). Kiểm: thêm cửa sổ sáu tháng; giá thế giới cùng kỳ. Ngày giả: mọi tháng khác trong mẫu làm phân bố so sánh.
**Q2. Giá thế giới tăng nhanh → P.** Cách chính: thay đổi P trong tháng (điểm %) theo % đổi giá thế giới cùng tháng và tháng trước, sai số Newey–West 3 trễ. Kiểm: thay đổi ba tháng; tách tháng tăng và tháng giảm; tách giai đoạn 2012–2019, 2020–5/2024, 6/2024–2026. Phép phải ra số không: giá thế giới của tháng SAU. Báo trước hai câu chuyện trái dấu: giá trong nước đi chậm → dấu trừ ngay trong tháng; người ta đổ xô mua → dấu cộng, có thể trễ.
**Q3. P rộng ra → U rộng ra.** Cách chính: thay đổi U theo thay đổi P cùng tháng và tháng trước. Kiểm: thay đổi ba tháng; ba giai đoạn như trên; dùng Pn thay P; đợt 6/2024 (P sụt do Nhà nước bán vàng) xem U có sụt không. Phép phải ra số không: thay đổi P của tháng SAU.
**Q4. Sức ép tỷ giá ngân hàng → U.** Khoảng cách giá bán ngân hàng tới trần = trần/giá bán − 1, trần = tỷ giá trung tâm × (1 + biên độ), từ 2016. Cách chính: bình quân U khi cách trần dưới 0,5% so với xa hơn; kiểm: thay đổi U theo thay đổi khoảng cách; theo thay đổi giá ngân hàng ba tháng; thêm P vào cùng phép tính.
**Q5. U rộng báo trước tỷ giá ngân hàng không.** % đổi giá ngân hàng ba tháng TỚI theo U tháng này, có và không có % đổi ba tháng QUA; đếm các lần U trên 2%.

## 3. Thế nào là sai
- Q1 sai nếu P không hẹp lại ở cả đợt 2 lẫn đợt 5, hoặc nhẫn hẹp lại y như vàng miếng ở đợt 5.
- Q2 sai (theo dấu nào thì nói dấu đó) nếu hệ số chính trái dấu và khoảng 95% không chứa 0. Khoảng chứa 0 thì bậc không quá thấp.
- Q3 sai nếu tổng hệ số cách chính bằng 0 hoặc âm, hoặc U không hẹp lại ở đợt 6/2024.
- Q4 sai nếu U khi sát trần không cao hơn khi xa trần.
- Phép đo hỏng nếu phép "tháng sau" cho p dưới 0,05.
- `muc_do` chỉ ghi khi khoảng 95% của cách chính không chứa 0 VÀ cùng dấu ở ba giai đoạn. Không thì để trống.
