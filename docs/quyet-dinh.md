# Các quyết định đã tự chọn khi viết phần mã (kế hoạch 1)

Bản thiết kế không nói tới mọi trường hợp. Dưới đây là những chỗ đã phải tự chọn, vì sao, và nếu chọn sai thì mất gì. Mã R dùng để tra lại.

## Số liệu

- **R1.** Danh sách chuỗi bắt buộc chỉ nằm ở `cauhinh/app.yaml`. Nếu sai: thêm lại một trường.
- **R2, R29, R33, R34.** Mỗi chuỗi lấy qua kết nối phải khai rõ công cụ, tham số, số nằm ở trường nào, kỳ ở trường nào, hệ số đổi đơn vị; chương trình không đoán. Nếu sai: phải khai thêm trường, hoặc một nguồn dự phòng không dùng được.
- **R3, R17, R32, R35.** Trang trả rỗng thì thử lại; nguồn đầu có số quá cũ thì thử nguồn kế; không giục hỏi lại nguồn vừa trả kỳ cũ. Nếu sai: tốn thêm vài lượt gọi, hoặc thiếu số tới lần chạy sau.
- **R4, R19.** Bước nhảy lớn phải được nguồn thứ hai xác nhận bằng số gần với số mới. Số cộng dồn mà giảm trong năm là bất thường. Nếu sai: nhiều số phải chờ xác nhận hơn.
- **R7.** "Hôm nay" tính theo giờ Việt Nam.
- **R13, R16.** Nguồn chưa rõ quyền lưu trữ chỉ được ghi một kỳ, một giá trị mỗi ngày. Nếu sai: số trong ngày cũ hơn vài giờ.
- **R14.** Từ chối kỳ ở tương lai, khóa viết hai lần, tệp `.yml`.
- **R24.** Số của kỳ chưa kết thúc không vào kho. Nếu sai: số công bố sớm vài ngày trễ một tuần.
- **R30, R44, R55.** Chuỗi chỉ có một nguồn mà nhảy mạnh thì chờ chủ app chép một dòng vào `da_dong_y_so`; dòng đó được in sẵn, và có tác dụng ngay ở bước `tai`. Nếu sai: thừa một khóa cấu hình.
- **R36.** Nhiều nguồn cùng kỳ thì dùng số của nguồn đứng trước; không khớp thì in cả hai. Nếu sai: đổi thứ tự trong mô tả chuỗi.
- **R47.** Bỏ dòng cuối tuần khi cùng câu trả lời có ngày trong tuần còn đủ mới. Nếu sai: mất số của phiên làm bù thứ Bảy, hiếm.
- **R53.** Chạy bù ngày thường thì lấy phiên đã chốt gần nhất, không lấy giá trong ngày. Nếu sai: số trễ một phiên.

## Chính sách và sự kiện

- **R5, R20.** Muốn ghi "đã ban hành" trở lên phải có văn bản gốc đã đối chiếu, đoạn trích nêu số hiệu. Nếu sai: phải trích thêm một câu có số hiệu.
- **R21, R40.** Bản gốc chỉ nhận từ trang cơ quan nhà nước hoặc tệp chủ app gửi; trang luật chỉ nhận luatvietnam.vn và thuvienphapluat.vn. Nếu sai: thêm tên miền vào danh sách.
- **R22.** Hai trang luật độc lập cùng nêu số hiệu thì cũng được ghi là đã ban hành, kèm lưu ý chưa đối chiếu bản gốc.
- **R26, R31.** Sự kiện biến mất hoặc mất bằng chứng thì giữ giai đoạn cũ và báo thiếu, không coi là chính sách đổi. Nếu sai: phải bổ sung bằng chứng, hoặc ghi thêm một dòng đồng ý bỏ.
- **R38.** Khai "đã ban hành" mà đã tới ngày hiệu lực thì tính là thiếu cho tới khi cập nhật. Nếu sai: phải sửa thêm một trường.
- **R39, R45.** Dự án luật, văn bản để trống số, và thông báo của Mỹ còn ở mức đề xuất thì không được ghi là đã ban hành. Đo trên khoảng 1.900 bản ghi thật của Federal Register: không đề xuất nào trong 632 bản lọt thành luật, 6 trong 794 quy định thật bị giữ lại. Nếu sai: quy định thật đó dừng ở "thống nhất nguyên tắc", kèm lý do.
- **R41.** Sự kiện chính trị cần hai nguồn khác cả tên lẫn trang. Nếu sai: tin Reuters và AP đọc trên cùng một báo chỉ tính là một.
- **R42, R54.** Vào hay ra khỏi tạm ngưng, bị thay thế, và mọi bước đổi của sự kiện chính trị đều cần bằng chứng lấy sau lần chạy trước. Nếu sai: phải tải lại một văn bản.
- **R50.** Luật chỉ đổi ngày thì in dòng "Lưu ý", kết luận vẫn theo bốn loại thay đổi của thiết kế. Nếu sai: đọc lướt "KHÔNG ĐỔI" có thể bỏ sót dòng lưu ý.
- **R56, thay R52.** Ghi tạm ngưng hoặc bị thay thế thì phải nêu mã của văn bản làm căn cứ (`can_cu_thoi_ap_dung`). Chưa đối chiếu bản gốc thì mốc vẫn được nhắc và tuần nào cũng có dòng lưu ý. Nếu sai: nêu nhầm một văn bản khác đã ban hành thì vẫn được ghi.

## Dự báo

- **R6.** Thêm lệnh `du-bao`; ngày ghi luôn là hôm nay. Nếu sai: bỏ một lệnh.
- **R24.** Không chấm dự báo khi kho đã có số trước lúc ghi.
- **R43, R49.** Chỉ nhận dự báo cho ngày mà lần chạy hằng tuần thật sự lưu số: thứ Sáu với giá lấy qua kết nối, thứ Tư với lãi suất Fed. Nếu sai: phải chọn thứ Sáu gần nhất thay cho cuối tháng, cuối quý.

## Lần chạy, nhật ký, an toàn dữ liệu

- **R8, R51.** Nhật ký ghi cả giai đoạn, nhãn, mốc ngày của từng sự kiện và các trang đã mở. Đổi khuôn này sau khi có nhật ký thật sẽ khó.
- **R9, R37.** Trang chính sách là nguồn bắt buộc, và danh sách phải lùi đủ tới lần chạy trước trừ 7 ngày. Nếu sai: có tuần báo thiếu oan khi văn bản quá dày.
- **R12.** Phép kiểm "repo có riêng tư không" xét đúng repo sẽ ghi vào.
- **R60, đổi quy định cũ.** Repo công khai chỉ được ghi khi có tên trong `da_dong_y_cong_khai`; lời đồng ý gắn với từng repo, nên bản sao ở repo khác vẫn bị chặn. GitHub không trả lời thì hỏi lại hai lần (sau 10 và 30 giây) rồi mới dừng, dù đã đồng ý. Nếu sai: phải thêm một dòng cấu hình.
- **R25, R27, R28.** Chương trình tự kiểm lịch sử git để chắc sổ dữ liệu chỉ được ghi thêm ở cuối. Nếu sai: chặn oan, mở bằng `da_dong_y_sua`.
- **R46.** Danh sách thông tư chỉ có 50 dòng, khoảng 16 ngày; giữ nguyên và báo thiếu khi không đủ. Nếu sai: tách theo từng bộ.

## Cách làm việc

- **R10.** Tách việc 7 thành hai phần. **R11.** Lời ghi công trong commit theo đúng agent đã viết.
- **R18, thay R15.** Mỗi việc có hai người soát. **R23.** Đẩy lên sau mỗi việc đã soát. **R48.** Lượt soát cuối chia làm nhiều đợt sửa.

## Giới hạn đã biết, chưa sửa

Số liệu:

- Chưa có lịch nghỉ lễ. Tuần nghỉ dài có thể báo tỷ giá hay VN-Index quá cũ; `du-bao` có thể gợi ngày 1/1.
- Số đầu tiên của mỗi chuỗi không có gì để so, phải xem bằng mắt.
- Trả lời thành công của BLS chưa kiểm được với trả lời thật.
- Tiêu đề lạ trên trang Cục Thống kê có thể làm chương trình lấy nhầm bài tháng trước; `tre_cong_bo_ngay` là lưới chặn cuối.
- Số cộng dồn đầu năm chỉ thấp hơn cuối năm trước một chút vẫn được nhận.
- Chạy bù ngày thường mà câu trả lời thiếu kỳ đã ghi, hoặc có số lạ của hôm nay kèm kỳ cũ của nguồn khác: chuỗi báo thiếu hôm đó, lần sau tự hết.
- Lần `tai` đầu trong ngày đôi khi báo thiếu, chạy lại thì đủ.
- Số đã đồng ý mà nguồn đã sang kỳ mới thì dự báo của kỳ đó có trường hợp không chấm được.
- Chuỗi ghi theo ngày gọi mà lần chạy đầu không rơi vào Chủ nhật: `du-bao` còn gợi thứ Sáu cho tới Chủ nhật đầu tiên.

Văn bản và sự kiện:

- Bản dự thảo tiếng Việt không tự nhận ra được khi dùng làm căn cứ "bị thay thế".
- Văn bản chỉ nhắc tới số hiệu của một luật khác vẫn có thể được tính là bản gốc của luật đó.
- Văn bản tiếng Anh ngoài Federal Register có chữ "propos" ở phần đầu bị giữ ở mức đề xuất.
- Một tệp chữ chứa hai văn bản thì có thể xét nhầm văn bản sau.
- Sự kiện mới ghi tạm ngưng mà chưa có căn cứ chỉ được ghi "phát tín hiệu"; từ tuần thứ hai chỉ `su-kien` nhắc lại.
- Tệp sự kiện bị hỏng thì hôm đó không nhắc mốc của nó, dù sự kiện vẫn báo thiếu.
- Vài địa chỉ web viết kiểu lạ không bị phát hiện, và đoạn trích dạng "tăng 3-5%" có thể xác nhận nhầm "-5%".

Kỹ thuật:

- Mã gõ sai trong `da_dong_y_so` không bị báo. `doi-chieu` viết lại tệp bằng chứng nên làm mất ghi chú `#` trong đó.
- Ghi dở giữa chừng có thể để lại tệp hỏng; git khôi phục được.
- Commit gộp chèn dòng vào giữa sổ dữ liệu, và khóa viết hai lần trong nhật ký, không bị bắt.
- Vài lỗi hiếm còn in thông báo tiếng Anh, ví dụ khi ổ đĩa đầy.
