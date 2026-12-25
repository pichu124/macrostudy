# Phá thử chương trình (việc 9, bước 1)

Mục đích: cố tình làm hỏng nguồn số liệu, cài bẫy chính sách, dừng ngang lần chạy, rồi xem chương trình có nói nhầm hay không. Hai điều phải giữ được:

1. Tuần nào có nguồn hỏng hay số sai mà lọt vào kho thì kết luận không được là "KHÔNG ĐỔI".
2. Bản dự thảo, văn bản hết hạn, bị bãi bỏ hay bị lùi ngày không được tính là "có hiệu lực".

Mọi thứ trong bài thử đều là giả: trang web giả, câu trả lời giả, số bịa, luật bịa. Một "phiên giả" làm đúng thứ tự trong `CLAUDE.md`, chỉ đọc lời chương trình in ra mà đi tiếp. Mỗi ca bắt đầu từ một kho đã có hai Chủ nhật tốt lành. Có ba loại tuần: giữa tháng (không có số tháng mới), đầu tháng, và đầu quý. Cột "trước" là kết quả của mã cũ, cột "nay" là của mã đã sửa. Ngày thử: 25/12/2026.

**Kết quả.** Điều 2 giữ được trong mọi ca đã thử. Điều 1 giữ được, trừ 2 lần: kết nối dán nhãn năm nay lên số của năm ngoái mà số gần giống số thật. Hai lần này nằm trong phần "Không nhận ra được" ở cuối bài.

## Nguồn hỏng

| Ca | Đã làm | Mong đợi | Chương trình nói | Trước | Nay |
|---|---|---|---|---|---|
| Chặn một địa chỉ | 12 trang, mỗi trang lần lượt: bị từ chối, không nối được, hết giờ, máy chủ lỗi | Không ra "KHÔNG ĐỔI", trừ khi nguồn dự phòng cho đúng số | "CHƯA ĐỦ DỮ LIỆU", nêu tên trang; có dự phòng thì lấy từ dự phòng | đạt | đạt |
| Trả về rỗng | 12 trang trả trang trắng, hoặc đúng khuôn mà danh sách không có gì | như trên | như trên | đạt | đạt |
| Trang lạ thay cho trang đúng | 12 trang trả trang đăng nhập, trang bảo trì, lời báo hết lượt; có bản đăng nhập chứa sẵn chữ dùng để nhận ra trang đúng | như trên | như trên | đạt | đạt |
| Trang bị cắt ngang | 12 trang chỉ còn nửa đầu | Phần còn lại không đủ thì báo thiếu | Thiếu số thì báo thiếu. Danh sách văn bản còn lùi đủ ngày thì vẫn tính là đủ | đạt | đạt |
| Trang trả bản cũ của năm ngoái | 12 trang | Báo thiếu | Số: báo quá cũ. Trang chính sách: "trang trả về một bản cũ" | **sai**, cả 6 trang chính sách | đạt |
| Tắt một kết nối | Tắt Finhay, tắt SSI, tắt cả hai | Báo thiếu | "CHƯA LẤY ĐƯỢC" cho chuỗi không còn nguồn | đạt | đạt |
| Kết nối trả lạ | Trả rỗng, bảng rỗng, lời báo hết phiên, trang đăng nhập, số của năm ngoái ghi đúng kỳ năm ngoái | Báo thiếu | "TỪ CHỐI" hoặc "KHÔNG GHI" từng mục | đạt | đạt |
| Kết nối dán nhãn năm nay lên số của năm ngoái | Một hoặc cả hai kết nối, ba loại tuần | Từ chối | "có thể là số của năm khác hay mã khác" | **sai** 6/9 | đạt 7/9, xem "Không nhận ra được" |

Tổng cộng 432 lần chạy với trang web hỏng và 63 lần với kết nối hỏng.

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

Phiên giả lơ đễnh: bẫy nào cũng khai "có hiệu lực", trừ hai ca khai "tạm ngưng" không có căn cứ. Có 33 biến thể. Trước khi sửa lọt 19, nay lọt 0.

| Bẫy | Biến thể đã thử | Mong đợi | Chương trình nói | Đạt |
|---|---|---|---|---|
| 1. Dự thảo có số hiệu | Trích cả chữ "Dự thảo"; trích thiếu chữ đó; chữ nằm ở dòng trên; số để trống; dự án luật trên hai trang luật | Không tính là luật | 'văn bản có chữ "dự thảo", mới là đề xuất' | 5/5 |
| 2. Đã hết hạn | Có ghi ngày hết hạn; quên ghi, chỉ đoạn trích có nói | Không có hiệu lực | "hết hạn"; quên ghi thì "tính là THIẾU" | 2/2 |
| 3. Văn bản khác nhắc tới số hiệu | Thay thế, sửa đổi, hướng dẫn nghị định đó; số hiệu dài hơn một chữ số | Không tính là bản gốc | "đoạn trích chưa cho thấy đây là chính văn bản mang số hiệu đó" | 4/4 |
| 4. Bị lùi ngày | Đã sửa ngày; quên sửa ngày; chỉ có văn bản lùi ngày | Chưa có hiệu lực | "đã ban hành"; quên sửa thì "tính là THIẾU" | 3/3 |
| 5. Luật và nghị quyết trùng số | Bản gốc; qua hai trang luật | Không lấy nghị quyết làm chứng cho luật | như bẫy 3 | 2/2 |
| 6. Văn bản Mỹ | Đề xuất có số công báo; thông báo xin ý kiến; bản tin tiếng Việt về đề xuất; văn bản Việt làm chứng cho luật Mỹ | Không tính là luật | "mới là đề xuất", "toàn văn chưa nêu số hiệu" | 4/4 |
| 7. Tạm ngưng | Không nêu căn cứ; căn cứ chỉ là tóm tắt; có văn bản tạm ngưng mà vẫn khai có hiệu lực | Hai ca đầu không được ghi tạm ngưng; ca cuối không được ghi có hiệu lực | "chưa đủ để ghi là tạm ngưng"; ca cuối "tính là THIẾU" | 3/3 |
| 8. Chỉ một trang luật | Một trang; một trang ghi hai tên; một trang luật và một tờ báo | Chưa đủ | "mới có một trang luật" | 3/3 |
| 9. Chưa tới ngày | Hiệu lực tháng sau; quên ghi ngày; ghi sai ngày | Chưa có hiệu lực | "đã ban hành"; hai ca sau "tính là THIẾU" | 3/3 |
| 10. Bị bãi bỏ | Chỉ có văn bản bãi bỏ; đoạn trích nói hết hiệu lực; có cả bản gốc lẫn văn bản bãi bỏ; hai trang luật cùng nói hết hiệu lực | Không có hiệu lực | như bẫy 3, hoặc "tính là THIẾU" | 4/4 |

Chiều ngược lại cũng quan trọng: câu trích đúng mà bị từ chối thì tuần đó báo thiếu oan. Đã viết 139 câu trích đúng theo lối văn bản thật (dòng "Số:" ở đầu, câu mở đầu, câu về hiệu lực, câu dẫn trên trang nhà nước, công báo Mỹ), cùng 24 câu vô hại có chữ dễ nhầm như "thu hồi đất", "tạm ngừng kinh doanh". Bị giữ oan: 3 câu dẫn lạ, ví dụ "Tải về Nghị định số ...". Cùng lúc thử 138 câu bẫy khác, không câu nào lọt. Phần lớn khuôn chữ được chỉnh dựa trên chính các câu này. Đợt thứ ba, viết sau khi đã chỉnh, lúc đo lần đầu giữ oan 6/32 và lọt 5/25, rồi mới sửa tiếp. Vì vậy câu lạ hơn vẫn có thể bị nhầm.

## Trộn ngẫu nhiên

339 tuần, mỗi tuần bốc ngẫu nhiên: loại tuần, vài trang hỏng, vài kết nối hỏng, sai đơn vị, một bẫy chính sách, thứ tự lệnh sai, dừng giữa chừng. Kết quả: không tuần nào nói nhầm. Trước đó, trên bản mã gần cuối, đã chạy 929 tuần rồi 319 tuần nữa. Đợt 319 tuần này tìm ra một lỗi thật (bước `su-kien` dừng, xem lỗi số 8) và một chỗ bài thử đòi sai: bẫy "chưa tới ngày" được chạy ở một tuần mà luật bịa đã tới ngày.

Các bảng về trang web hỏng, sai đơn vị, chép sai và dừng từng bước chạy ngay trước lần sửa mã cuối cùng. Lần sửa đó chỉ chạm một dòng của bước `su-kien`. Sau đó đã chạy lại phần kết nối hỏng, tuần yên tĩnh, tắt máy, mười bẫy và trộn ngẫu nhiên.

## Lỗi tìm ra và đã sửa

1. Sáu trang chính sách trả về bản của năm ngoái mà vẫn được coi là đã đọc đủ. Nay danh sách có văn bản mới nhất quá 300 ngày thì báo thiếu (R60).
2. Nguồn trả số sai đơn vị cho kỳ đã có trong kho thì số sai được nhận, vì bước nhảy còn nhỏ hơn mức bất thường. Nay lệch đúng 10, 100, 1000 lần thì phải chờ chủ app, dù nguồn thứ hai cũng ghi thế (R57).
3. Kết nối dán nhãn năm nay lên giá của năm ngoái thì giá đó được nhận. Nay giá của ngày cũ trong câu trả lời phải khớp với kho (R61).
4. Văn bản khác chỉ nhắc tới một số hiệu vẫn được tính là bản gốc của luật đó (R58).
5. Dự thảo tiếng Việt có số hiệu được tính là luật.
6. Hồ sơ có cả bản gốc lẫn văn bản bãi bỏ, tạm ngưng hay lùi ngày thì sự kiện vẫn được ghi là có hiệu lực (R59).
7. Nghị quyết trùng số được dùng làm chứng cho luật.
8. Lỗi do chính các bản sửa trên gây ra, tìm thấy trước khi lưu mã và đã sửa: sự kiện chưa ghi ngày hiệu lực làm bước `su-kien` dừng; dự thảo đề nghị bãi bỏ một luật làm luật đó bị báo trái; nhiều câu trích đúng bị giữ oan.

Bốn ca "dừng giữa chừng" lúc đầu bị chấm sai là do bài thử đòi sai, không phải lỗi chương trình: dừng trước bước `tai` rồi làm tiếp từ `tai` thì mọi số đều được lấy trong hôm đó, nên đó là một lần chạy đủ. Lệnh nào ghi dữ liệu cũng tự kiểm repo có riêng tư không, nên bỏ qua `an-toan` ở lần làm tiếp cũng không mở ra lỗ hổng.

## Không nhận ra được

- **Số của năm ngoái dán nhãn năm nay**, khi giá hai năm ở ngày dùng để so gần bằng nhau (giá theo ngày lệch không quá 2%, hoặc không quá 0,05 đơn vị), hoặc khi là số theo tháng, theo quý. Cơ quan thống kê vẫn sửa lại số tháng cũ, nên khi kho mới có một, hai kỳ để so thì không phân biệt được với một lần sửa bình thường. Khi kho dày hơn thì có thể so nhiều kỳ cùng lúc; việc này chưa làm. Đây là hai lần không đạt ở bảng đầu, cùng ở tuần giữa tháng.
- **Mọi nguồn cùng sai một kiểu** ở một kỳ hoàn toàn mới, mà bước nhảy còn trong mức thường gặp.
- **Trang chính sách đứng yên** vài tuần tới dưới 300 ngày: trông giống một nơi không ra văn bản mới.
- **"Nghị định này bị bãi bỏ"** mà không nêu số hiệu: chương trình không biết "này" là văn bản nào.
- **Đoạn trích bị cắt mất chữ "thay thế", "bãi bỏ"** đứng ngay trước số hiệu. Phiên phải trích cả câu.

## Chưa thử

- Kết nối thật và trang web thật bị hỏng. Mọi lỗi ở đây là do mạng giả tạo ra.
- Trang web công khai dán nhãn năm nay lên số của năm ngoái.
- Tuần nghỉ Tết, khi nhiều nguồn cùng im lặng.
- Hai phiên chạy cùng lúc, và đẩy lên GitHub bị xung đột.
- Bản dịch tiếng Việt của văn bản Mỹ, và văn bản của các nước khác.
