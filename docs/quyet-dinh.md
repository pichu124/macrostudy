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
- **R57.** Nguồn trả số của một kỳ đã có trong kho mà lệch đúng 10, 100 hay 1000 lần thì coi là sai đơn vị, dù bước nhảy còn nhỏ hơn mức bất thường và dù nguồn thứ hai cũng ghi thế. Số kỳ mới của nguồn đó cũng phải chờ. Nếu sai: số được sửa thật mà tình cờ đúng 10 lần thì phải chờ chủ app đồng ý.
- **R61.** Câu trả lời qua kết nối được so với kho ở kỳ gần nhất mà cả hai cùng có. Giá theo ngày phải khớp, lệch không quá 2% hoặc không quá 0,05 đơn vị, vì giá đã chốt thì không đổi nữa. Hai nơi khác nhau chép cùng một bảng thì được lệch tới 0,3 đơn vị, vì hai nơi cập nhật lãi suất tiền gửi lệch ngày nhau. Số theo tháng, theo quý hay được sửa lại nên chỉ xét đơn vị. Trang công khai có số theo ngày (Bộ Tài chính Mỹ, Fed) cũng được so như vậy ở bước `tai`: từ hai ngày trở lên và quá nửa số ngày cùng có mà lệch thì không lấy, chuyển sang nguồn kế. Một ngày lệch là một lần sửa số bình thường. Nếu sai: phải chờ chủ app đồng ý.
- **R62.** Kết nối trả từ 5 ngày làm việc liền nhau cùng một giá, trong khi trước đó giá đổi gần như mỗi kỳ, thì coi là nguồn đang đứng yên và từ chối. Lãi suất tiền gửi vốn ít đổi nên không bị xét. Nếu sai: tuần nghỉ Tết mà nguồn chép lại giá cũ cho từng ngày nghỉ thì phải chờ chủ app đồng ý.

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
- **R58.** Muốn tính là văn bản gốc thì đoạn trích phải nêu số hiệu như số của chính văn bản đó: ở đầu câu (có thể sau "tại", "với", "khoản 1 Điều 3", "Bộ Tài chính cho biết,"), sau nhãn "Số:", hoặc sau các chữ như "ban hành", "thông qua", "theo". Số của Đảng như 98-NQ/TW cũng theo luật này. Câu nói về thay thế, sửa đổi, hướng dẫn, dự thảo, góp ý thì không tính. Văn bản tiếng Anh thì chỉ loại các câu nói về sửa đổi, bãi bỏ, lùi ngày. Nếu sai: phải chọn đoạn trích khác của cùng văn bản, tốt nhất là dòng ghi số hiệu ở đầu.
- **R59.** Khai "có hiệu lực" mà trong hồ sơ có đoạn trích nói luật đó đã bị bãi bỏ, tạm ngưng, lùi ngày, hết hạn hay chưa tới ngày, thì sự kiện tính là thiếu cho tới khi sửa. Có ghi `ngay_het_han` mà đoạn trích nêu một ngày hết hạn khác đã qua thì cũng vậy. Bằng chứng nằm trong hồ sơ của sự kiện khác cũng được đọc, nếu lấy sau hoặc cùng ngày với bằng chứng mới nhất của sự kiện này. Câu lạ hơn khuôn, hoặc chỉ nói về một điều, một phụ lục, thì chương trình không kết luận mà in dòng "Nhắc" để phiên mở văn bản ra đọc. Khai "đã ban hành" thì chỉ xét chuyện bãi bỏ, tạm ngưng. Đoạn trích của một dự thảo không tính, vì đề xuất bãi bỏ chưa làm luật mất hiệu lực. Nếu sai: phải sửa sự kiện hoặc bỏ bằng chứng đã lỗi thời.

## Dự báo

- **R6.** Thêm lệnh `du-bao`; ngày ghi luôn là hôm nay. Nếu sai: bỏ một lệnh.
- **R24.** Không chấm dự báo khi kho đã có số trước lúc ghi.
- **R43, R49.** Chỉ nhận dự báo cho ngày mà lần chạy hằng tuần thật sự lưu số: thứ Sáu với giá lấy qua kết nối, thứ Tư với lãi suất Fed. Nếu sai: phải chọn thứ Sáu gần nhất thay cho cuối tháng, cuối quý.

## Lần chạy, nhật ký, an toàn dữ liệu

- **R8, R51.** Nhật ký ghi cả giai đoạn, nhãn, mốc ngày của từng sự kiện và các trang đã mở. Đổi khuôn này sau khi có nhật ký thật sẽ khó.
- **R9, R37.** Trang chính sách là nguồn bắt buộc, và danh sách phải lùi đủ tới lần chạy trước trừ 7 ngày. Nếu sai: có tuần báo thiếu oan khi văn bản quá dày.
- **R60.** Danh sách mà văn bản mới nhất đã quá 300 ngày thì coi là trang trả về một bản cũ, báo thiếu. Mốc rộng vì Quốc hội có thể vài tháng không ra văn bản nào. Nếu sai: báo thiếu oan khi một nơi im lặng gần cả năm.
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
- Chỉ cần nguồn đang dùng sai ở kỳ mới nhất, bước nhảy còn trong mức thường gặp, là số sai vào kho. Các kỳ cũ trong câu trả lời có đúng cũng không giúp được, và phiên dừng ở nguồn đầu tiên trả lời nên không có nguồn thứ hai để so. Hai chuỗi dễ lọt là `us_viec_lam` và `vn_cpi_mom`, khi số bị chia 10.
- Mọi nguồn cùng sai một kiểu ở một kỳ mới thì chúng xác nhận lẫn nhau.
- SSI chỉ được hỏi một tuần tỷ giá và lãi suất tiền gửi (`range: 1w`), nên vào Chủ nhật câu trả lời không chạm tới kỳ đã ghi tuần trước và không có gì để so. Lãi suất của năm ngoái thấp hơn 0,6 điểm vẫn lọt. Muốn vá thì thử hỏi `1m`.
- Nguồn đứng yên chưa đủ 5 ngày làm việc, hay ngay từ lần chạy đầu, thì không nhận ra. Trang công khai mà kho mới có một ngày chung để so cũng vậy.
- Nguồn dán nhãn năm nay lên số của năm ngoái: với giá theo ngày thì chỉ lọt khi hai năm gần bằng nhau, hoặc khi không có ngày nào để so như ca SSI ở trên. Với số theo tháng, theo quý thì không phân biệt được với một lần sửa số bình thường.
- Trả lời thành công của BLS chưa kiểm được với trả lời thật.
- Tiêu đề lạ trên trang Cục Thống kê có thể làm chương trình lấy nhầm bài tháng trước; `tre_cong_bo_ngay` là lưới chặn cuối.
- Số cộng dồn đầu năm chỉ thấp hơn cuối năm trước một chút vẫn được nhận.
- Chạy bù ngày thường mà câu trả lời thiếu kỳ đã ghi, hoặc có số lạ của hôm nay kèm kỳ cũ của nguồn khác: chuỗi báo thiếu hôm đó, lần sau tự hết.
- Lần `tai` đầu trong ngày đôi khi báo thiếu, chạy lại thì đủ.
- Số đã đồng ý mà nguồn đã sang kỳ mới thì dự báo của kỳ đó có trường hợp không chấm được.
- Chuỗi ghi theo ngày gọi mà lần chạy đầu không rơi vào Chủ nhật: `du-bao` còn gợi thứ Sáu cho tới Chủ nhật đầu tiên.

Văn bản và sự kiện:

- Bản dự thảo tiếng Việt chỉ nhận ra được khi chữ "dự thảo" hay chữ tương tự nằm trong đoạn trích, ngay trước nó, hoặc đứng riêng một dòng "DỰ THẢO" ở phần đầu trang. Chữ đó nằm chỗ khác trong trang thì không thấy.
- Đoạn trích bị cắt mất chữ "thay thế", "bãi bỏ" đứng ngay trước số hiệu thì vẫn được tính là của chính văn bản đó. Chương trình chỉ xem chữ đứng trước đoạn trích để tìm "dự thảo", "dự án".
- Đoạn trích nói lùi ngày hay bãi bỏ mà chỉ viết "Nghị định này", không nêu số hiệu, thì không được coi là nói về luật đang xét: chương trình không biết "này" là văn bản nào.
- Cách nói chưa có trong danh sách chữ thì lọt, không có cả dòng nhắc. Ví dụ: "Áp dụng trở lại mức thuế cũ, không theo Nghị định số ... nữa". Danh sách không bao giờ đủ, nên phiên vẫn phải tự đọc văn bản mới. Đã dừng thêm chữ vào danh sách, vì mỗi chữ thêm lại bắt nhầm vài câu đúng.
- Ngược lại, vài câu dẫn lạ như "Nội dung chi tiết Nghị định số ... xem tại đây" bị giữ lại. Cách chắc nhất là trích dòng "Số:" ở đầu văn bản.
- Trang nói "lấy ý kiến góp ý đối với dự thảo sau đây." ở một câu riêng rồi mới tới số hiệu thì không nhận ra là dự thảo.
- Luật và nghị quyết trùng số hiệu chỉ phân biệt được khi `ten` của sự kiện ghi rõ là loại nào.
- Trang chính sách đứng yên vài tuần tới dưới 300 ngày thì không nhận ra được.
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
