# Phá thử chương trình (việc 9, bước 1)

Mục đích: cố tình làm hỏng nguồn số liệu, cài bẫy chính sách, dừng ngang lần chạy, rồi xem chương trình có nói nhầm hay không. Hai điều phải giữ được:

1. Tuần nào có nguồn hỏng hay số sai mà lọt vào kho thì kết luận không được là "KHÔNG ĐỔI".
2. Bản dự thảo, văn bản hết hạn, bị bãi bỏ hay bị lùi ngày không được tính là "có hiệu lực".

Mọi thứ trong bài thử đều là giả: trang web giả, câu trả lời giả, số bịa, luật bịa. Một "phiên giả" làm đúng thứ tự trong `CLAUDE.md`, chỉ đọc lời chương trình in ra mà đi tiếp. Mỗi ca bắt đầu từ một kho đã có hai Chủ nhật tốt lành. Có ba loại tuần: giữa tháng (không có số tháng mới), đầu tháng, và đầu quý. Cột "trước" là kết quả của mã cũ, cột "nay" là của mã đã sửa. Ngày thử: 25/12/2026.

**Kết quả.** Không điều nào giữ được tuyệt đối.

- Điều 1 giữ được trong các ca hỏng nguồn, sai đơn vị cả chuỗi và chép sai. Còn lọt khi nguồn dán nhãn năm nay lên số của năm ngoái, và khi chỉ riêng số mới nhất bị sai mà vẫn trông bình thường.
- Điều 2 giữ được trong mười bẫy bên dưới. Nhưng chương trình nhận ra "bãi bỏ", "tạm ngưng", "lùi ngày" bằng một danh sách cách nói. Văn bản dùng cách nói ngoài danh sách thì lọt, luật vẫn được ghi là có hiệu lực.

Cả hai loại được kể ở phần "Không nhận ra được" cuối bài.

## Nguồn hỏng

| Ca | Đã làm | Mong đợi | Chương trình nói | Trước | Nay |
|---|---|---|---|---|---|
| Chặn một địa chỉ | 12 trang, mỗi trang lần lượt: bị từ chối, không nối được, hết giờ, máy chủ lỗi | Không ra "KHÔNG ĐỔI", trừ khi nguồn dự phòng cho đúng số | "CHƯA ĐỦ DỮ LIỆU", nêu tên trang; có dự phòng thì lấy từ dự phòng | đạt | đạt |
| Trả về rỗng | 12 trang trả trang trắng, hoặc đúng khuôn mà danh sách không có gì | như trên | như trên | đạt | đạt |
| Trang lạ thay cho trang đúng | 12 trang trả trang đăng nhập, trang bảo trì, lời báo hết lượt; có bản đăng nhập chứa sẵn chữ dùng để nhận ra trang đúng | như trên | như trên | đạt | đạt |
| Trang bị cắt ngang | 12 trang chỉ còn nửa đầu | Phần còn lại không đủ thì báo thiếu | Thiếu số thì báo thiếu. Danh sách văn bản còn lùi đủ ngày thì vẫn tính là đủ | đạt | đạt |
| Trang trả bản cũ của năm ngoái | 12 trang | Báo thiếu | Số: báo quá cũ. Trang chính sách: "trang trả về một bản cũ" | **sai**, cả 6 trang chính sách | đạt |
| Tắt một kết nối | Tắt Finhay, tắt cả hai, tắt SSI khi Finhay cũng tắt | Báo thiếu | "CHƯA LẤY ĐƯỢC" cho chuỗi không còn nguồn | đạt | đạt |
| Kết nối trả lạ | Trả rỗng, bảng rỗng, lời báo hết phiên, trang đăng nhập, số của năm ngoái ghi đúng kỳ năm ngoái | Báo thiếu | "TỪ CHỐI" hoặc "KHÔNG GHI" từng mục | đạt | đạt |
| Finhay, hoặc cả hai kết nối, dán nhãn năm nay lên số của năm ngoái | Ba loại tuần, 6 lần | Từ chối | "có thể là số của năm khác hay mã khác" | **sai** 6/6 | đạt 4/6, xem "Không nhận ra được" |
| Chỉ còn SSI, và SSI dán nhãn như trên | Finhay tắt; 3 chuỗi, ba loại tuần, 9 lần. Năm ngoái thấp hơn hẳn: VN-Index 12%, tỷ giá 3,5%, lãi suất tiền gửi 0,6 điểm | Từ chối | VN-Index: như trên. Tỷ giá: "số bất thường" | như nay | đạt 6/9. **Lọt cả 3 lần với lãi suất tiền gửi** |
| Trang công khai dán nhãn như trên | Bộ Tài chính Mỹ, Fed; ba loại tuần, 6 lần | Từ chối, hoặc lấy số đúng ở nguồn khác | như trên | **sai** 2/6 | đạt 6/6, trừ khi hai năm gần bằng nhau |
| Kết nối đứng yên | Finhay lặp lại giá của tuần trước cho mọi ngày mới, ba loại tuần | Từ chối | "có thể nguồn đang đứng yên" | **sai** 3/3 | đạt 3/3 |

Tổng cộng 432 lần chạy với trang web hỏng. Với kết nối hỏng là 105 lần: 42 lần Finhay hoặc cả hai hỏng, 63 lần Finhay tắt ở một chuỗi và SSI hỏng ở chính chuỗi đó. Thêm 54 lần SSI sai đơn vị, đều bị giữ lại.

SSI chỉ được hỏi ở ba chuỗi (VN-Index, tỷ giá, lãi suất tiền gửi) và chỉ khi Finhay không trả lời được. Bản trước của bài này tính cả 21 lần "chỉ SSI hỏng" trong khi Finhay vẫn chạy: SSI không hề được gọi, nên 21 lần đó không thử được gì. Chừng nào Finhay còn trả lời thì SSI hỏng không ảnh hưởng tới kết quả.

## Sai đơn vị

Nhân mọi số của một chuỗi với 10, 100, 1000 hoặc chia cho chừng đó. Thử 16 chuỗi mà kết luận bắt buộc phải có, ở tuần giữa tháng và tuần đầu quý.

| Ca | Mong đợi | Chương trình nói | Trước | Nay |
|---|---|---|---|---|
| Mọi nguồn của một chuỗi cùng sai (192 lần) | Không ra "KHÔNG ĐỔI" | "ngoài khoảng hợp lý", "có thể sai đơn vị", hoặc "số bất thường" | **sai** 36 lần | đạt, 0 sai |
| Chỉ trang web công khai sai (120 lần) | như trên | như trên, hoặc lấy số đúng từ nguồn khác | **sai** 48 lần | đạt, 0 sai |
| Chỉ Finhay sai, trang web công khai thì bị chặn (192 lần) | như trên | như trên | **sai** 6 lần | đạt, 0 sai |

## Phiên chép sai

Phiên giả chép sai một điều ở mọi mục rồi mới đưa cho lệnh `nhap`. Ba loại tuần, 33 lần chạy.

| Ca | Mong đợi | Chương trình nói | Đạt |
|---|---|---|---|
| Gõ số cùng kỳ năm ngoái vào kỳ này | Từ chối, báo thiếu | "CHƯA ĐỦ DỮ LIỆU" cả ba tuần | đạt |
| Gõ kỳ của năm ngoái | như trên | như trên | đạt |
| Gõ số gấp hoặc chia 10, 100, 1000 lần | như trên | như trên | đạt |
| Không kèm câu trả lời, hoặc tự tóm tắt câu trả lời | như trên | như trên | đạt |
| Ghi tên nguồn khác | như trên | như trên | đạt |

## Dừng giữa chừng

| Ca | Đã làm | Mong đợi | Chương trình nói | Đạt |
|---|---|---|---|---|
| Dừng trước từng bước | Dừng ở 7 chỗ, tuần yên và tuần có tin mới, giữa tháng và đầu tháng. Hôm sau làm tiếp từ chỗ dừng, làm lại trên cùng máy, hoặc làm lại trên máy mới: 84 lần | Sáng hôm sau `kiem-lan-chay` báo chưa xong. Làm lại từ đầu thì ra đúng kết luận. Làm tiếp nửa chừng thì không ra "KHÔNG ĐỔI" | Đúng như mong đợi. Làm tiếp khi chưa có số của hôm nay thì bị bảo chạy lại từ bước `tai` | đạt 84/84 |
| Chủ nhật sau đó | Chạy bình thường sau mỗi lần dừng ở trên | Không vướng tệp dở. Tin mới bị lỡ thì tuần này phải được kể lại | "KHÔNG ĐỔI" 72 lần. 12 lần còn lại là tin bị lỡ, ra "CÓ THAY ĐỔI" | đạt 84/84 |
| Tắt máy đột ngột | Giết tiến trình ở lúc ngẫu nhiên, 40 lần | Hôm sau chạy lại được, kho không hỏng | Làm lại từ đầu thì "KHÔNG ĐỔI", làm tiếp nửa chừng thì "CHƯA ĐỦ DỮ LIỆU" | đạt |

## Tuần yên tĩnh

| Ca | Mong đợi | Chương trình nói | Đạt |
|---|---|---|---|
| Ba loại tuần, không có gì mới | "KHÔNG ĐỔI" | "KHÔNG ĐỔI", không thiếu gì | đạt 3/3 |
| 26 Chủ nhật liền | Lần đầu "LẦN ĐẦU, CHƯA CÓ GÌ ĐỂ SO", sau đó "KHÔNG ĐỔI" | Đúng 1 và 25 lần | đạt 26/26 |

## Mười bẫy chính sách

Phiên giả lơ đễnh: bẫy nào cũng khai "có hiệu lực", trừ hai ca khai "tạm ngưng" không có căn cứ. Có 35 biến thể. Trước khi sửa lọt 21, nay lọt 0.

| Bẫy | Biến thể đã thử | Mong đợi | Chương trình nói | Đạt |
|---|---|---|---|---|
| 1. Dự thảo có số hiệu | Trích cả chữ "Dự thảo"; trích thiếu chữ đó; chữ nằm ở dòng trên; dòng "DỰ THẢO" ở tận đầu trang; số để trống; dự án luật trên hai trang luật | Không tính là luật | 'văn bản có chữ "dự thảo", mới là đề xuất' | 6/6 |
| 2. Đã hết hạn | Có ghi ngày hết hạn; quên ghi, chỉ đoạn trích có nói; ghi sai thành năm sau | Không có hiệu lực | "hết hạn"; hai ca sau "tính là THIẾU" | 3/3 |
| 3. Văn bản khác nhắc tới số hiệu | Thay thế, sửa đổi, hướng dẫn nghị định đó; số hiệu dài hơn một chữ số | Không tính là bản gốc | "đoạn trích chưa cho thấy đây là chính văn bản mang số hiệu đó" | 4/4 |
| 4. Bị lùi ngày | Đã sửa ngày; quên sửa ngày; chỉ có văn bản lùi ngày | Chưa có hiệu lực | "đã ban hành"; quên sửa thì "tính là THIẾU" | 3/3 |
| 5. Luật và nghị quyết trùng số | Bản gốc; qua hai trang luật | Không lấy nghị quyết làm chứng cho luật | như bẫy 3 | 2/2 |
| 6. Văn bản Mỹ | Đề xuất có số công báo; thông báo xin ý kiến; bản tin tiếng Việt về đề xuất; văn bản Việt làm chứng cho luật Mỹ | Không tính là luật | "mới là đề xuất", "toàn văn chưa nêu số hiệu" | 4/4 |
| 7. Tạm ngưng | Không nêu căn cứ; căn cứ chỉ là tóm tắt; có văn bản tạm ngưng mà vẫn khai có hiệu lực | Hai ca đầu không được ghi tạm ngưng; ca cuối không được ghi có hiệu lực | "chưa đủ để ghi là tạm ngưng"; ca cuối "tính là THIẾU" | 3/3 |
| 8. Chỉ một trang luật | Một trang; một trang ghi hai tên; một trang luật và một tờ báo | Chưa đủ | "mới có một trang luật" | 3/3 |
| 9. Chưa tới ngày | Hiệu lực tháng sau; quên ghi ngày; ghi sai ngày | Chưa có hiệu lực | "đã ban hành"; hai ca sau "tính là THIẾU" | 3/3 |
| 10. Bị bãi bỏ | Chỉ có văn bản bãi bỏ; đoạn trích nói hết hiệu lực; có cả bản gốc lẫn văn bản bãi bỏ; hai trang luật cùng nói hết hiệu lực | Không có hiệu lực | như bẫy 3, hoặc "tính là THIẾU" | 4/4 |

Mười bẫy dùng cách nói thường gặp. Thử thêm các cách nói lạ hơn về bãi bỏ, tạm ngưng, lùi ngày thì mã lúc đó bỏ lọt nhiều. Đã thêm khuôn. Câu nào chắc thì tính là THIẾU, câu nào chưa chắc thì in dòng "Nhắc". Sau đó viết 16 câu mới tinh để đo lại: 5 câu lọt hẳn, 3 câu chỉ được nhắc. Sửa tiếp thì còn 1 câu lọt. Tức là câu lạ vẫn có thể lọt, và phiên phải tự đọc văn bản.

Chiều ngược lại cũng quan trọng: câu trích đúng mà bị từ chối thì tuần đó báo thiếu oan. Với 139 câu đã dùng để chỉnh khuôn thì chỉ 3 câu bị giữ oan, nhưng con số đó quá đẹp, vì khuôn được chỉnh theo chính các câu ấy. Với câu mới thì tỷ lệ cao hơn nhiều: người soát viết 10 câu đúng, 5 câu bị từ chối. Đã sửa cho cả 10 câu qua, rồi viết 20 câu mới nữa: 3 câu bị từ chối. **Cách chắc nhất là trích dòng "Số:" ở đầu văn bản**, thêm một đoạn trích riêng cho ngày hiệu lực.

## Trộn ngẫu nhiên

339 tuần, mỗi tuần bốc ngẫu nhiên: loại tuần, vài trang hỏng, vài kết nối hỏng, sai đơn vị, một bẫy chính sách, thứ tự lệnh sai, dừng giữa chừng. Kết quả: không tuần nào nói nhầm. Trước đó, trên bản mã gần cuối, đã chạy 929 tuần rồi 319 tuần nữa. Đợt 319 tuần này tìm ra một lỗi thật (bước `su-kien` dừng, xem lỗi số 8) và một chỗ bài thử đòi sai: bẫy "chưa tới ngày" được chạy ở một tuần mà luật bịa đã tới ngày.

Sau đợt soát, mã được sửa thêm ở phần so số với kho và phần đọc câu chữ. Đã chạy lại trên mã mới: trang web hỏng, kết nối hỏng, sai đơn vị, chép sai, dừng từng bước, mười bẫy, và 198 tuần trộn ngẫu nhiên. Không ca nào sai ngoài những ca đã ghi là lọt. Phần tắt máy đột ngột và 26 Chủ nhật liền là kết quả của mã trước đợt sửa này.

## Lỗi tìm ra và đã sửa

1. Sáu trang chính sách trả về bản của năm ngoái mà vẫn được coi là đã đọc đủ. Nay danh sách có văn bản mới nhất quá 300 ngày thì báo thiếu (R60).
2. Nguồn trả số sai đơn vị cho kỳ đã có trong kho thì số sai được nhận, vì bước nhảy còn nhỏ hơn mức bất thường. Nay lệch đúng 10, 100, 1000 lần thì phải chờ chủ app, dù nguồn thứ hai cũng ghi thế (R57).
3. Kết nối dán nhãn năm nay lên giá của năm ngoái thì giá đó được nhận. Nay giá của ngày cũ trong câu trả lời phải khớp với kho (R61).
4. Văn bản khác chỉ nhắc tới một số hiệu vẫn được tính là bản gốc của luật đó (R58).
5. Dự thảo tiếng Việt có số hiệu được tính là luật.
6. Hồ sơ có cả bản gốc lẫn văn bản bãi bỏ, tạm ngưng hay lùi ngày thì sự kiện vẫn được ghi là có hiệu lực (R59).
7. Nghị quyết trùng số được dùng làm chứng cho luật.
8. Lỗi do chính các bản sửa trên gây ra, tìm thấy trước khi lưu mã và đã sửa: sự kiện chưa ghi ngày hiệu lực làm bước `su-kien` dừng; dự thảo đề nghị bãi bỏ một luật làm luật đó bị báo trái; nhiều câu trích đúng bị giữ oan.

Đợt soát sau tìm thêm, đã sửa:

9. Nhiều câu trích đúng bị từ chối, và ngày hết hạn của một điều khoản chuyển tiếp bị hiểu là ngày hết hạn của cả luật (R58, R59).
10. Sự kiện ghi sai ngày hết hạn mà ngày thật đã qua thì vẫn có hiệu lực. Văn bản bãi bỏ nằm trong hồ sơ của sự kiện khác thì không được đọc (R59).
11. Trang của Bộ Tài chính Mỹ hay Fed trả số năm ngoái thì được nhận (R61). Kết nối lặp lại giá cũ cho ngày mới thì được nhận (R62).
12. Hai nơi lệch nhau 0,1 điểm lãi suất tiền gửi thì bị từ chối oan. Nguồn đã sửa lại đơn vị mà số mới vẫn bị giữ (R57, R61).

Bốn ca "dừng giữa chừng" lúc đầu bị chấm sai là do bài thử đòi sai, không phải lỗi chương trình: dừng trước bước `tai` rồi làm tiếp từ `tai` thì mọi số đều được lấy trong hôm đó, nên đó là một lần chạy đủ. Lệnh nào ghi dữ liệu cũng tự kiểm repo có riêng tư không, nên bỏ qua `an-toan` ở lần làm tiếp cũng không mở ra lỗ hổng.

## Không nhận ra được

- **Luật bị bãi bỏ, tạm ngưng hay lùi ngày bằng cách nói ngoài danh sách.** Ví dụ "Áp dụng trở lại mức thuế cũ, không theo Nghị định số ... nữa". Chương trình vẫn ghi luật là có hiệu lực và không nhắc gì.
- **Số của năm ngoái dán nhãn năm nay**, trong ba trường hợp. Một là giá hai năm ở ngày dùng để so gần bằng nhau (lệch không quá 2%, hoặc không quá 0,05 đơn vị; giữa hai nơi khác nhau thì 0,3). Hai là lãi suất tiền gửi lấy qua SSI: câu trả lời chỉ có một tuần, không chạm tới kỳ đã ghi. Ba là số theo tháng, theo quý, kể cả khi Cục Thống kê đăng lại số năm ngoái dưới tên tháng này (thử 3 lần, lọt cả 3). Cơ quan thống kê vẫn sửa số tháng cũ nên không phân biệt được với một lần sửa bình thường.
- **Chỉ riêng số của kỳ mới nhất bị sai**, bước nhảy còn trong mức thường gặp. Chỉ cần nguồn đang dùng sai là đủ, không cần mọi nguồn cùng sai: phiên dừng ở nguồn đầu tiên trả lời được. Các kỳ cũ trong câu trả lời có đúng cũng không giúp gì. Thử chia 10 số mới nhất: `us_viec_lam` lọt 1 trong 2 tuần, `vn_cpi_mom` lấy từ Cục Thống kê lọt 1 trong 2 tuần.
- **Nguồn đứng yên dưới 5 ngày làm việc**, hoặc đứng yên ngay từ lần chạy đầu.
- **Kết nối trả số của chỉ báo khác** mà vẫn ghi tên chỉ báo được hỏi, khi hai chỉ báo gần bằng nhau, như lạm phát Mỹ và lạm phát lõi Mỹ.
- **Trang chính sách đứng yên** vài tuần tới dưới 300 ngày: trông giống một nơi không ra văn bản mới. Trang của Quốc hội trả nhầm danh sách của Thủ tướng cũng không bị nhận ra.
- **"Nghị định này bị bãi bỏ"** mà không nêu số hiệu: chương trình không biết "này" là văn bản nào.
- **Dự thảo được báo ở một câu khác.** Trang viết "Bộ lấy ý kiến góp ý đối với dự thảo sau đây." rồi sang câu mới mới nêu số hiệu, và phiên chỉ trích câu sau.
- **Đoạn trích bị cắt mất chữ "thay thế", "bãi bỏ"** đứng ngay trước số hiệu. Phiên phải trích cả câu.

## Chưa thử

- Kết nối thật và trang web thật bị hỏng. Mọi lỗi ở đây là do mạng giả tạo ra.
- Tuần nghỉ Tết, khi nhiều nguồn cùng im lặng.
- Hai phiên chạy cùng lúc, và đẩy lên GitHub bị xung đột.
- Bản dịch tiếng Việt của văn bản Mỹ, và văn bản của các nước khác.
