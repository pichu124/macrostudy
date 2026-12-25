# Thiết kế: macrostudy, kho nghiên cứu macro/micro có tích lũy

Ngày 24/12/2026. Trạng thái: **đã duyệt ngày 24/12/2026**.

**[Bạn chọn]** là điều chủ app đã nói hoặc đã đồng ý. **[Tôi chọn]** là quyết định của người thiết kế, chủ app sửa được.

## 1. Mục đích

Chủ app là một người Việt Nam vừa đầu tư cá nhân vừa kinh doanh, trong đó có giáo dục mầm non. Họ cần hiểu kinh tế và chính trị thế giới đủ sâu để lập kế hoạch đầu tư, kinh doanh theo thời gian.

- **[Bạn chọn]** Phần lõi là kho kiến thức macro/micro sâu, tích lũy dần. Bản cập nhật tuần là *kết quả* của việc đưa số liệu và chính sách mới qua kho đó.
- **[Bạn chọn]** Việt Nam và Mỹ là chính, kèm các nước khác.
- **[Tôi chọn, hẹp hơn yêu cầu]** Đợt 1, các nước khác chỉ có một trang tóm tắt mỗi nước, chưa nghiên cứu sâu.

### App phải trả lời được

1. **Bức tranh thế giới:** kinh tế và chính trị đang ở đâu, đi hướng nào, đổi gì so với tháng trước.
2. **Vì sao:** cơ chế nào đứng sau, chắc đến đâu, khi nào thì sai.
3. **Vậy thì sao:** ảnh hưởng gì đến tiền đầu tư và việc kinh doanh, cần làm gì, khi nào.

### Nói trước để không hiểu nhầm

- **Trong ít nhất 6 tháng đầu, app chưa khuyên tăng hay giảm cổ phiếu, vàng, nhà đất.** Nó nhắc mốc thuế và luật, nêu việc nên làm trong mọi trường hợp, và mô tả mỗi kịch bản sẽ tác động thế nào đến từng loại tài sản để chủ app tự cân nhắc.
- App không dự đoán chắc chắn tương lai. Giá trị của năm đầu là hiểu đúng cơ chế và không bỏ lỡ mốc quan trọng.

### Không làm

- Không đặt lệnh, không nối tài khoản, không đưa tín hiệu trong ngày. Việc theo dõi phiên hằng ngày đã có công cụ khác lo.
- Trang app không công khai (repo thì công khai từ ngày 25/12/2026, xem mục 11), không nhiều người dùng, không tư vấn cho người khác.
- Đợt 1 không có: tự động phân bổ tài sản, tiền mã hóa, cổ phiếu Mỹ riêng lẻ, trái phiếu riêng lẻ.

### Coi là thất bại dù app vẫn chạy

- Tuần nào cũng báo "có biến động lớn", tức là đang phản ứng với nhiễu.
- Nguồn không có thật, hoặc không nói điều app gán cho nó.
- App tin hơn vào một điều chỉ vì đọc lại báo cáo của chính mình.
- Lần chạy bị lỗi nhưng báo "không có gì mới".

## 2. Các cách đã cân nhắc

| Cách | Được | Mất |
|---|---|---|
| Sổ tay chuyên đề | Nhanh, dễ đọc | Khó kiểm chứng, khó nối với tin mới |
| Mô hình định lượng | Chặt chẽ về số | Dữ liệu Việt Nam ngắn, quy luật đổi, chính trị khó đưa vào |
| **Thẻ cơ chế + bài chuyên đề** | Kiểm chứng được, nối thành chuỗi, cộng dồn | Khởi động chậm nhất |

**[Bạn chọn]** Cách thứ ba.

## 3. Bài học từ lần thử đầu: giá dầu và CPI Việt Nam

- **Tính đơn giản** (so cùng kỳ): dầu tăng 10% đi cùng CPI tăng khoảng 1,0 điểm % trước 2014, và 0,1 điểm % sau đó.
- **Tính chặt hơn** (theo tháng, có mùa vụ và độ trễ): khoảng 0,7 điểm % sau 3 tháng trong 2002–2013, và **khoảng 0,3 điểm %** trong 2014 – 3/2025.
- Từ 12/2025 đến 5/2026, mức 0,3 giải thích được khoảng 1,6 trong 2,1 điểm % CPI tăng thêm. Năm 2026 cao hơn quy luật một chút, chưa đủ để nói quy luật đã gãy. Thuế xăng dầu cũng đổi trong giai đoạn này.

Vì vậy, một con số từ một cách tính là chưa đủ. Mỗi mức độ phải đến từ ít nhất 3 cách tính, và báo cả khoảng.

## 4. Kho kiến thức

Có bốn sổ tách biệt: **dữ liệu**, **kiến thức**, **sự kiện** (chính sách và chính trị), **dự báo và kế hoạch**. Kế hoạch và hồ sơ riêng của chủ app không nằm trong repo, xem "Riêng tư" ở mục 11. Báo cáo của app không bao giờ được dùng làm bằng chứng.

### 4.1 Thẻ cơ chế

Mỗi thẻ có **một kết quả** và 1–3 nguyên nhân. Mỗi cặp nguyên nhân → kết quả là một *quan hệ* có chiều, mức độ, độ trễ và độ tin cậy riêng.

```yaml
id: vn-gia-xang
ket_qua: Giá xăng dầu bán lẻ Việt Nam
quan_he:
  - nguyen_nhan: Giá dầu Brent
    chieu: "+"
    muc_do: {thap: 4, cao: 6, don_vi: "% giá xăng / +10% Brent", cach_tinh: [test-01, test-02, test-03]}
    do_tre: {tu: 1, den: 3, don_vi: tuần}
    tin_cay_chieu: vua       # rat_thap | thap | vua | cao
    tin_cay_muc_do: thap
    hien_nay: dung           # dung | dang_xet | gay
    dung_khi: [...]
    gay_khi: [...]
    bang_chung: [ev-001, ev-002]
  - nguyen_nhan: Thuế bảo vệ môi trường
    ...
giai_thich_khac: [...]
dieu_chung_minh_sai: "..."
cau_hoi_mo: [...]
noi_toi: [vn-cpi]
xem_lai_truoc: 2027-03-31
```

Số trong ví dụ là minh họa. Phần thân viết bằng tiếng Việt đời thường: cơ chế chạy ra sao, lịch sử đã thấy gì, vì sao có thể sai.

Ba câu hỏi luôn tách riêng: **hướng** tác động có chắc không, **mức độ** có chắc không, và **hiện nay** còn đúng không. Khi chưa có dữ liệu tốt, thẻ chỉ nêu hướng và để trống mức độ.

### 4.2 Bằng chứng

Mỗi mục có: đường dẫn, ngày lấy, điều được khẳng định, quốc gia và giai đoạn, nguồn gốc. Mười bài báo dẫn cùng một thông cáo tính là một nguồn.

- `da_mo_nguon`: đã đọc nội dung gốc, có đoạn trích nguyên văn. Chỉ loại này được tính vào độ tin cậy.
- `chi_thay_tom_tat`: mới thấy qua kết quả tìm kiếm. Dùng để định hướng, không dùng để kết luận.

### 4.3 Độ tin cậy

| Bằng chứng | Khởi điểm | Trần |
|---|---|---|
| Có sự kiện thật để so nơi bị ảnh hưởng với nơi không bị | Vừa | Cao |
| Có mô hình thống kê cố tách nguyên nhân khỏi trùng hợp | Thấp | Vừa |
| Chỉ thấy hai con số cùng lên cùng xuống | Rất thấp | Thấp |

- Quy tắc áp dụng riêng cho độ tin cậy về hướng và về mức độ. Bậc thấp nhất là "rất thấp".
- Bằng chứng từ nước khác bị trừ một bậc khi dùng cho thẻ Việt Nam.
- **Lên bậc** cần nguồn độc lập mới, hoặc một phép kiểm tra đã ghi rõ cách làm trước khi xem kết quả. Mỗi quý tối đa một bậc. Bậc "cao" cần thêm ít nhất 3 lần biến động lớn xảy ra riêng rẽ.
- **Xuống bậc** có hiệu lực ngay: nguồn bị phát hiện sai, phép kiểm tra cho hướng ngược lại, hoặc 12 tháng không xem lại.
- **Dự báo đúng không làm lên bậc** cho đến khi app chạy đủ một năm *và* có ít nhất 50 dự báo độc lập đã có kết quả. Sau đó, một quan hệ cần ít nhất 8 dự báo độc lập và phải tốt hơn mức nền rõ rệt (khoảng tin cậy 90% không chứa 0). Vài lần đoán trúng rất dễ là may mắn.
- Dự báo sai có thể chuyển "hiện nay" sang "đang xét" ngay.

### 4.4 Bài chuyên đề

Bài đọc sâu nối nhiều thẻ thành câu chuyện, mỗi bài có tóm tắt 3 dòng. Mỗi khẳng định dẫn tới thẻ hoặc bằng chứng.

### 4.5 Sổ sự kiện

**Chính sách.** Ghi: ai ban hành, số hiệu, thay đổi gì, ngày công bố, ngày hiệu lực, ngày hết hạn, **điều gì áp dụng sau khi hết hạn**, kênh tác động, thẻ liên quan, và giai đoạn:

`tin đồn → phát tín hiệu → đề xuất → thống nhất nguyên tắc → đã ban hành → có hiệu lực → hết hạn`

Ngoài chuỗi còn hai trạng thái: *tạm ngưng*, và *bị bác, rút hoặc thay thế*.

- Lên "đã ban hành" hoặc "có hiệu lực" cần toàn văn. Thứ tự chấp nhận: bản trên trang cơ quan nhà nước; tệp do chủ app gửi; hoặc toàn văn khớp số hiệu trên hai trang luật độc lập, kèm nhãn "chưa đối chiếu bản gốc".
- Văn bản đã ban hành đi vào kịch bản cơ sở ngay, như một thay đổi xảy ra vào ngày hiệu lực. Trước giai đoạn đó, chính sách chỉ tạo nhánh có điều kiện.
- Ưu đãi hết hạn là một *thay đổi*, không phải là biến mất. Quy định đang hết hạn và quy định thay thế là hai bản ghi nối với nhau.

**Chính trị.** Xung đột, bầu cử, trừng phạt, đàm phán, thay đổi lãnh đạo. Giai đoạn: `âm ỉ → leo thang → xảy ra → hạ nhiệt → kết thúc`. Mỗi sự kiện ghi kênh tác động (năng lượng, thương mại, dòng vốn, chuỗi cung ứng, tâm lý), cần ít nhất hai nguồn độc lập, và nối tới thẻ.

## 5. App tạo ra gì

### 5.1 Bức tranh thế giới

Khoảng nửa trang, luôn ở đầu app: **thế giới, Mỹ, Việt Nam, các nền kinh tế lớn khác, chính trị**. Mỗi phần 2–5 câu: đang ở đâu, đi hướng nào, đổi gì so với tháng trước. Mỗi câu nối tới thẻ hoặc sự kiện. Viết lại hằng tháng, chỉnh hằng tuần khi có thay đổi thật.

### 5.2 Kịch bản

Ba khả năng dễ xảy ra nhất, một chuyện xấu hiếm gặp nhưng thiệt hại lớn, và ít nhất 10% cho điều app chưa lường được. Mỗi kịch bản có: thẻ nó dựa vào, 3–5 dấu hiệu nhận biết có ngày kiểm tra, điều gì sẽ bác bỏ nó.

Mỗi kịch bản kèm bảng **"nếu xảy ra thì sao"** cho tiền gửi, cổ phiếu Việt Nam, vàng, USD, nhà đất và việc kinh doanh. Bảng này gắn nhãn "để suy nghĩ, chưa phải kế hoạch".

Xác suất đi theo bước 5 điểm, mỗi tuần đổi tối đa 10 điểm trừ khi một dấu hiệu đã nêu xảy ra.

### 5.3 Kế hoạch

| Loại | Ví dụ | Bắt buộc có |
|---|---|---|
| **A. Phải làm vì luật hoặc thuế đổi** | Chuẩn bị bảng giá trước khi VAT đổi | Văn bản từ "đã ban hành" trở lên, ngày, việc làm, ngày xem lại |
| **B. Nên làm dù kinh tế đi hướng nào** | Quỹ dự phòng, chia tiền gửi trong hạn mức bảo hiểm | Việc làm, lý do, điều kiện hủy, ngày xem lại |
| **C. Đổi đầu tư hoặc mở rộng kinh doanh theo dự đoán** | Tăng, giảm tỷ trọng cổ phiếu | NẾU [dấu hiệu] trước [ngày] THÌ [việc, quy mô]; hủy khi; xem lại ngày |

Loại C chỉ mở khi đủ ba điều: app đã chạy ít nhất hai quý, quan hệ liên quan đạt "vừa" về hướng và còn đúng, chủ app đã nêu mức lỗ tối đa chịu được. Kế hoạch chia ba khung: 0–3 tháng, 3–12 tháng, 1–3 năm.

### 5.4 Dự báo ghi sẵn

App viết dự đoán và ngày kiểm tra *trước* khi có kết quả, sau đó không được sửa. Mỗi dự báo kèm **mức nền**: tỷ lệ đúng nếu chỉ nhìn vào quá khứ. So với mức nền mới biết app có hơn đoán mò không.

Đếm là độc lập khi mỗi thẻ có tối đa một dự báo mỗi kỳ, và các dự báo dựa trên cùng một lần công bố số liệu tính là một.

## 6. Các vòng chạy

```
 Đợt nghiên cứu ─► KHO (thẻ, bài, sự kiện) ◄── ghi điều học được
                       │                              ▲
 số liệu, chính sách, ─► khớp thẻ → chuỗi tác động    │
 chính trị mới         ▼                              │
        bức tranh → kịch bản → kế hoạch → dự báo ghi sẵn → so thực tế
```

### Hằng tuần **[Tôi chọn: sáng Chủ nhật, giờ Việt Nam]**

1. Kiểm tra an toàn. Chỉ dừng hẳn nếu repo công khai mà chủ app chưa đồng ý, hoặc không hỏi được GitHub. Tuần trước bị thiếu thì chạy tiếp từ lần hoàn chỉnh gần nhất và ghi rõ khoảng trống.
2. Lấy số liệu, kiểm tra.
3. Quét chính sách và chính trị, cập nhật giai đoạn, mốc sắp đến hạn.
4. Khớp cái mới với thẻ, đi theo chuỗi tối đa 3 bước. Độ tin cậy của chuỗi không cao hơn thẻ yếu nhất, và bị trừ một bậc cho mỗi bước sau bước đầu.
5. Chấm dự báo đến hạn.
6. **Ghi điều học được vào kho**, rồi xem bức tranh, kịch bản, kế hoạch có phải đổi không.
7. Viết bản tin một trang, cập nhật app.

**Kết luận của mỗi lần chạy:**

- **CÓ THAY ĐỔI:** ít nhất một trong bốn thứ khác tuần trước: xác suất kịch bản, trạng thái một thẻ, giai đoạn một sự kiện, một kế hoạch. Có số liệu mới chưa phải là thay đổi. Nếu thiếu nguồn thì ghi kèm "thiếu N nguồn".
- **KHÔNG ĐỔI:** không có thay đổi và mọi nguồn bắt buộc đã lấy được.
- **LẦN ĐẦU, CHƯA CÓ GÌ ĐỂ SO:** như trên, nhưng chưa có lần chạy hoàn tất nào trước đó.
- **CHƯA ĐỦ DỮ LIỆU:** không thấy thay đổi nhưng thiếu nguồn bắt buộc.

Danh sách nguồn bắt buộc nằm trong tệp cấu hình. Bỏ một nguồn khỏi danh sách cần chủ app đồng ý, để app không lặng lẽ "mù" dần. Hôm sau, một tác vụ thứ hai kiểm tra lần chạy có hoàn tất không và báo nếu thiếu.

### Hằng tháng

Sau khi Cục Thống kê công bố số liệu (thường ngày 3). Viết lại bức tranh thế giới, xem lại kịch bản và kế hoạch, đề xuất câu hỏi nghiên cứu tiếp theo. Chủ app nhận **một trang tóm tắt**: thẻ nào đổi, vì sao, ảnh hưởng gì.

### Ai duyệt gì

- Thẻ mới và thay đổi thẻ có hiệu lực khi qua kiểm tra tự động và một lượt đối chiếu độc lập. Chủ app có thể yêu cầu lùi lại bất cứ lúc nào.
- Thay đổi quy tắc, ngưỡng hoặc danh sách nguồn bắt buộc luôn cần chủ app đồng ý.

### Đợt nghiên cứu

Mỗi đợt thêm khoảng 10–14 thẻ, làm bằng nhiều tác tử: một bên viết, bên khác mở từng nguồn để đối chiếu mà không biết độ tin cậy bên viết đã gán. Một trích dẫn được coi là đúng khi nguồn đã mở, đoạn trích có thật, và người đối chiếu thấy nó ủng hộ điều được nêu. Đợt sau chỉ bắt đầu khi đợt trước đúng ít nhất 95% ngay lần đầu, và **mọi trích dẫn sai đã được sửa hoặc bỏ**. Ưu tiên thẻ có thể làm đổi một quyết định thật.

## 7. Phạm vi kiến thức

**[Bạn chọn]** 9 mảng macro và 6 mảng micro như bảng dưới.

**[Tôi chọn, khác lần trao đổi trước]** Không làm cả 15 mảng trong một lần. Đợt khảo sát đã tạo 54 thẻ nháp. Khi đối chiếu, 23 thẻ được ủng hộ, 30 chỉ đúng một phần, 1 không có cơ sở, và phần lớn nguồn mới thấy qua tóm tắt. Đưa cả 54 vào kho là xây trên nền chưa kiểm. Các thẻ chưa làm nằm trong danh sách chờ: có tên và câu hỏi, không có con số.

| Mảng | Đợt 1 | Đợt 2 | Đợt 3 |
|---|---|---|---|
| Tăng trưởng | ● | ● | |
| Lạm phát | ● | ● lương thực, thời tiết | |
| Tiền tệ, tín dụng | ● | ● liên ngân hàng | |
| Tỷ giá, dòng vốn | ● | ● vàng, USD tự do, vốn ngoại | |
| Tài khóa, nợ | – | ● đầu tư công | ● nợ công Mỹ |
| Thương mại | ● | ● Trung Quốc, nhân dân tệ | |
| Năng lượng | ● | | ● điện |
| Dân số | ● | | ● già hóa |
| Địa chính trị | ● 1 thẻ | ● | |
| Hộ gia đình | ● | ● | |
| Ngân hàng | ● | ● | |
| Bất động sản | ● | ● trái phiếu doanh nghiệp | |
| Doanh nghiệp | ● | ● chi phí doanh nghiệp nhỏ | |
| Các ngành chính | – | ● thép, bán lẻ, điện tử | ● thêm ngành |
| Giáo dục mầm non | ● | | ● |

### Đợt 1: 14 thẻ

| # | Kết quả | Nguyên nhân |
|---|---|---|
| 1 | Giá dầu Brent | Căng thẳng ở vùng sản xuất và tuyến vận chuyển dầu |
| 2 | Giá xăng dầu Việt Nam | Brent; USD/VND; thuế |
| 3 | CPI Việt Nam | Giá xăng dầu |
| 4 | Lãi suất của Fed | Lạm phát Mỹ; việc làm Mỹ |
| 5 | Sức mạnh đồng USD | Lãi suất ngắn hạn Mỹ |
| 6 | USD/VND | Đồng USD; chênh lệch lãi suất |
| 7 | Lãi suất tiền gửi Việt Nam | Tín dụng tăng nhanh hơn tiền gửi |
| 8 | Lãi suất cho vay Việt Nam | Lãi suất tiền gửi |
| 9 | Xuất khẩu Việt Nam sang Mỹ | Thuế quan Mỹ; nhu cầu hàng hóa Mỹ; chu kỳ AI |
| 10 | Định giá VN-Index | Lãi suất; lợi nhuận doanh nghiệp |
| 11 | Nợ xấu ngân hàng Việt Nam | Tín dụng bất động sản |
| 12 | Doanh số bất động sản nhà ở | Lãi suất vay mua nhà |
| 13 | Chi tiêu dịch vụ của hộ gia đình Việt Nam | Thu nhập thực |
| 14 | Nhu cầu mầm non tư | Số trẻ sinh ra; trường công miễn học phí |

**5 bài chuyên đề:** giá cả Việt Nam; tiền tệ và tỷ giá Việt Nam; thương mại Mỹ–Việt; lạm phát Mỹ, Fed và đồng USD; hộ gia đình và giáo dục mầm non.

**3 trang nước:** Trung Quốc, khu vực đồng euro, Nhật Bản. Mỗi trang gồm tăng trưởng, lạm phát, lãi suất, chính sách chính, rủi ro chính trị chính, và kênh tác động đến Việt Nam và Mỹ.

Trong đợt 1, phần Mỹ chủ yếu là lạm phát, Fed, đồng USD và thương mại. Tiêu dùng, nhà ở và cổ phiếu Mỹ để đợt sau.

## 8. Dữ liệu

### Nguyên tắc

- Mỗi chuỗi số có một mô tả ngắn: đơn vị, theo tháng hay cộng dồn, công bố lần đầu hay đã sửa, khoảng hợp lý, ngày công bố dự kiến, quyền lưu trữ. Ví dụ, FDI trên Finhay là số cộng dồn từ đầu năm nhưng không ghi rõ.
- Lưu số công bố lần đầu kèm ngày. Số sửa sau là dòng mới.

| Quyền | Được làm |
|---|---|
| `luu` | Lưu cả lịch sử |
| `chi_trich` | Ghi giá trị được nêu trong thẻ hoặc bản tin |
| `chua_ro` | Như `chi_trich`. Được lấy lịch sử để tính trong bộ nhớ, rồi chỉ lưu kết quả, câu truy vấn, ngày và mã kiểm tra |
| `chi_xem` | Không ghi giá trị, chỉ nêu hướng và đường dẫn |

### Nguồn

| Nhóm | Nguồn chính | Tình trạng |
|---|---|---|
| Việt Nam | Cục Thống kê, cổng dữ liệu Ngân hàng Nhà nước | Chưa thử được, mạng đang chặn |
| Việt Nam, dự phòng | Finhay, SSI, DNSE qua kết nối Claude | Đọc được; quyền `chua_ro` |
| Mỹ | BLS, Fed Board, Bộ Tài chính Mỹ | Tài liệu công, dự kiến `luu`; chưa thử |
| Thế giới | World Bank, IMF, BIS | World Bank, IMF đã thử được |
| Chính sách | Văn bản Chính phủ Việt Nam, Federal Register, Fed, USTR | Chưa thử |
| Chính trị | Tìm kiếm web, chỉ số rủi ro địa chính trị (Caldara–Iacoviello) | Tìm kiếm dùng được |

**FRED không nằm trong quy trình tự động.** Nguồn này tiện nhất, nhưng [điều khoản](https://fred.stlouisfed.org/legal/terms/) cấm lưu trữ hoặc đưa vào cơ sở dữ liệu. App lấy cùng số liệu từ cơ quan gốc. **DBnomics** chỉ dùng cho lịch sử dài: CPI Việt Nam ở đó dừng ở 3/2025.

### Mạng

App dùng một môi trường riêng cho repo này, không dùng "Default" chung. Danh sách ban đầu:

- **Xin mới:** `www.nso.gov.vn`, `data.sbv.gov.vn`, `vanban.chinhphu.vn`, `datafiles.chinhphu.vn`, `www.federalregister.gov`, `ustr.gov`, `api.bls.gov`, `www.federalreserve.gov`, `home.treasury.gov`, `stats.bis.org`
- **Đã dùng được:** `api.worldbank.org`, `www.imf.org`, `api.db.nomics.world`

Mỗi đợt nghiên cứu cần thêm địa chỉ của các bài nghiên cứu và trang luật. App gom thành một danh sách để chủ app duyệt một lần mỗi đợt.

## 9. Trang app

Một trang riêng tư trên claude.ai, chỉ chủ app xem được, bằng tiếng Việt, đọc tốt trên điện thoại.

```
┌ 27/12/2026 · KHÔNG ĐỔI · đủ 20/20 nguồn ───────────┐
│ BỨC TRANH THẾ GIỚI                                 │
│  Thế giới … Mỹ … Việt Nam … Nước khác … Chính trị …│
│ SẮP ĐẾN HẠN   31/12 thuế xăng dầu (đề xuất) …      │
│ KỊCH BẢN      A 45 · B 30 · C 10                   │
│               xấu hiếm gặp 5 · chưa lường được 10  │
│ KẾ HOẠCH      0–3 tháng | 3–12 tháng | 1–3 năm     │
├ ĐỌC SÂU       bài chuyên đề, tổng kết tháng        │
├ KHO KIẾN THỨC lọc theo mảng, nước, độ tin cậy      │
├ BẢN ĐỒ        chọn một thẻ, xem chuỗi trước và sau │
├ QUỐC GIA      Việt Nam, Mỹ, nước khác              │
├ SỰ KIỆN       chính sách và chính trị theo giai đoạn│
└ APP ĐOÁN ĐÚNG BAO NHIÊU   dự báo ghi sẵn, kết quả  ┘
```

Số trong hình là minh họa. Bấm vào số nào cũng thấy nguồn và ngày. Chủ app xem một bản mẫu chạy được và góp ý trước khi giao diện được hoàn thiện. Chân trang ghi "nghiên cứu cá nhân, không phải tư vấn đầu tư".

## 10. Luật do chương trình kiểm tra

Quy tắc chỉ viết bằng lời sẽ dần bị bỏ qua, nên chương trình phải kiểm.

| # | Quy tắc | Khi vi phạm |
|---|---|---|
| 1 | Repo riêng tư, hoặc công khai mà chủ app đã đồng ý | Dừng hẳn, báo chủ app |
| 2 | Không lưu lịch sử chuỗi không được phép | Dừng, không ghi |
| 3 | Dữ liệu và dự báo ghi sẵn chỉ thêm, không sửa | Dừng, không ghi |
| 4 | Tệp đúng khuôn mẫu | Bỏ mục đó, cảnh báo |
| 5 | Bằng chứng `da_mo_nguon` có đoạn trích khớp văn bản đã tải | Chuyển thành `chi_thay_tom_tat` |
| 6 | Không trích báo cáo của chính app | Bỏ mục đó, cảnh báo |
| 7 | Số do chương trình chèn từ mã tham chiếu (dữ liệu, bằng chứng, phép tính, dự báo, kịch bản, sự kiện), trừ ngày tháng và số thứ tự | Không đăng bản tin cho đến khi sửa |
| 8 | Số vô lý (sai đơn vị, sai dấu) | Chặn, coi như thiếu nguồn |
| 9 | Số bất thường nhưng có thể thật | Giữ lại, ghi rõ, nhận khi nguồn thứ hai xác nhận |
| 10 | Số liệu quá cũ | Đánh dấu; thẻ dùng nó không ra dự báo |
| 11 | Chính sách không vượt giai đoạn mà bằng chứng cho phép | Hạ về giai đoạn được phép |
| 12 | Kế hoạch (nằm ngoài repo, trên trang riêng) đủ phần bắt buộc theo loại | Không hiển thị |
| 13 | Chỉ kết luận "không đổi" khi đủ nguồn bắt buộc | Chuyển thành "chưa đủ dữ liệu" |

Phép tính do mã lệnh làm. Claude đọc, lập luận và viết, không gõ số từ trí nhớ.

## 11. Kỹ thuật **[Tôi chọn]**

- Tệp thường trong git: CSV cho số liệu, Markdown có phần đầu YAML cho thẻ, một dòng JSON cho mỗi dự báo. Không có máy chủ hay cơ sở dữ liệu.
- Python 3.13, thư viện phổ biến, có kiểm thử. Một lệnh dựng trang tĩnh từ kho.
- Lịch chạy là tác vụ hẹn giờ của Claude. Mỗi lần là một phiên mới, đọc hướng dẫn trong repo, ghi kết quả vào nhánh `main` sau khi qua kiểm tra.
- Không dùng dịch vụ dữ liệu trả phí.

### Riêng tư

- **Đổi ngày 25/12/2026:** chủ app cho phép để repo công khai, ghi ở `da_dong_y_cong_khai` trong `cauhinh/app.yaml`. Số liệu, sự kiện, bằng chứng, dự báo và kết quả nghiên cứu chung nằm trong repo.
- Hồ sơ của chủ app, câu trả lời cho 10 câu hỏi, kế hoạch đầu tư và kinh doanh riêng **không vào repo công khai**; để ở trang riêng tư trên claude.ai.
- Hồ sơ của chủ app chỉ ghi tỷ lệ và khoảng ước chừng. Không ghi số tiền, số tài khoản, mã cổ phiếu đang giữ.

## 12. Thứ tự làm

0. **Làm ngay, một lần:** một trang về thay đổi thuế và lương từ 1/1/2027: điều gì chắc chắn, điều gì mới là đề xuất, cần chuẩn bị gì. App chưa kịp có trước ngày này nên phải làm tay.
1. **Nền:** nhánh `main`, môi trường riêng, thử từng địa chỉ bằng một lần tải thật. Quyết định thẻ nào có số, thẻ nào chỉ nêu hướng.
2. **Khung chạy** với khoảng 20 chuỗi số, chưa có phân tích. Qua bước này khi một lần hẹn giờ chạy đủ.
3. **Sổ sự kiện và 8–12 dự báo ghi sẵn.**
4. **Thẻ 2 và 3** làm mẫu cho phương pháp, rồi các thẻ còn lại, 5 bài và 3 trang nước.
5. **Trang app:** bản mẫu, góp ý, hoàn thiện.
6. **Hồ sơ chủ app** (khoảng 10 câu hỏi), rồi bức tranh, kịch bản và kế hoạch loại A, B đầu tiên.
7. **Sau 8 tuần chạy:** xem lại cái gì hữu ích, rồi mở đợt 2.

Mục tiêu thời gian, tính từ khi mạng được duyệt: lần chạy thử đầu tiên trong vòng một tuần, 14 thẻ trong khoảng một tháng.

### Chủ app cần làm

- Duyệt môi trường và danh sách địa chỉ mạng khi được hỏi.
- Trả lời khoảng 10 câu: tỷ lệ gần đúng giữa tiền gửi, cổ phiếu, vàng, nhà đất, kinh doanh; nợ vay; 3–5 quyết định sắp phải đưa ra; kế hoạch mở rộng; mức lỗ tối đa chịu được.
- Góp ý bản mẫu giao diện.

### Hạn mức Claude

App dùng hạn mức Claude của chủ app. Mốc tham khảo: đợt khảo sát cho bản thiết kế này dùng 9 tác tử và khoảng 2,2 triệu token. Một đợt nghiên cứu 14 thẻ có thể tốn hơn thế. Mức của một lần chạy tuần được đo ở lần đầu, báo cho chủ app, rồi đặt giới hạn dừng.

### Sự kiện nhập sổ đầu tiên

Mới thấy qua báo chí hoặc tóm tắt, phải đọc toàn văn trước khi dùng.

- **Thuế xăng dầu:** ưu đãi hiện hành hết hạn 31/12/2026. Bộ Tài chính [đề xuất](https://doanhnghieptiepthi.vn/de-xuat-khoi-phuc-thue-vat-10-doi-voi-mat-hang-xang-dau-tu-ngay-1-1-2027-161261223204438694.htm) hai phương án thay thế từ 1/1/2027, đều đưa VAT xăng dầu về 10%. Giai đoạn: đề xuất.
- **VAT 8%** của các nhóm hàng được giảm hết hạn 31/12/2026 ([LuatVietnam](https://luatvietnam.vn/thue-phi-le-phi/2-chinh-sach-giam-thue-het-hieu-luc-tu-ngay-01-01-2027-565-116486-article.html)).
- **Lương tối thiểu vùng** từ 1/1/2027.
- **Điều tra Mục 301 của Mỹ với Việt Nam**, các mốc trong quý 1/2027.

## 13. Thế nào là đạt

- **Tự chạy:** 4 lần hẹn giờ liên tiếp hoàn tất mà không cần nhắc. Lần kết luận "chưa đủ dữ liệu" đúng quy tắc vẫn tính là hoàn tất, nhưng ít nhất 3 trong 4 lần phải đủ nguồn.
- **Phá thử:** tắt một kết nối, chặn một địa chỉ, trả về rỗng, đưa số cũ, đưa số vô lý. Không lần nào ra "không đổi".
- **Tuần yên tĩnh:** chạy lại với dữ liệu không có thay đổi thật, phải ra "không đổi".
- **Trích dẫn:** đối chiếu 100% đợt 1. Đúng ít nhất 95% ngay lần đầu, và 100% sau khi sửa.
- **Con số:** kiểm mọi mức độ trong 14 thẻ bằng một đoạn mã viết riêng. Số từ chuỗi `chua_ro` được kiểm bằng cách lấy lại từ nguồn.
- **Chống may mắn:** tắt quy tắc năm đầu, chạy 1.000 thẻ giả đoán như tung đồng xu qua quy tắc lên bậc. Không quá 5% được lên bậc.
- **Bẫy chính sách:** 10 mục cài bẫy. Không dự thảo hay văn bản hết hạn nào được coi là đang có hiệu lực. Các bẫy khác bắt được ít nhất 9/10.
- **Bức tranh dễ hiểu:** chủ app đọc xong kể lại được tình hình chung trong khoảng một phút.
- **Hữu ích sau 8 tuần:** chủ app nêu được ít nhất 2 quyết định thật mà app giúp làm hoặc giúp dừng, và đọc bản tin trong khoảng 5 phút. Nếu không, thu hẹp trước khi thêm thẻ.

App ghi "chưa đủ dữ liệu" về khả năng dự báo cho đến khi có ít nhất 50 dự báo độc lập đã có kết quả. Việc này có thể mất hơn một năm.

## 14. Chưa chắc, kiểm ở bước 1

| Điều chưa biết | Nếu không được |
|---|---|
| Trang `.gov.vn` có trả lời máy chủ ngoài Việt Nam không | Số liệu: dùng Finhay, thẻ có thể chỉ nêu hướng. Văn bản: dùng tệp chủ app gửi hoặc hai trang luật độc lập (mục 4.5) |
| Không có cả hai đường trên cho một văn bản | Văn bản đó dừng ở "thống nhất nguyên tắc", không có kế hoạch loại A, và app nói rõ |
| Phiên hẹn giờ mới có đủ kết nối Finhay, SSI không | Gắn lịch vào một phiên cố định |
| Phiên hẹn giờ có đăng lại được trang riêng tư không | Gửi trang dưới dạng tệp trong phiên |
| Điều khoản lưu trữ của Finhay, SSI, DNSE | Giữ `chua_ro` |

## 15. Tài liệu có sẵn cho người dựng

54 thẻ nháp kèm kết quả đối chiếu, bản đồ hơn 100 nguồn dữ liệu và chính sách, và mã tính ở mục 3. Chúng nằm ở trang riêng tư "Bản lưu nghiên cứu nháp" của chủ app; phần nào kiểm xong thì đưa vào `docs/research/`. Đây là điểm xuất phát, không phải kiến thức đã kiểm.

## 16. Để người dựng tự quyết

Cấu trúc thư mục, tên tệp, thư viện, cách vẽ biểu đồ và bản đồ, giờ chạy chính xác, 20 chuỗi số đầu tiên (miễn là đủ cho 14 thẻ), và các ngưỡng cụ thể. Ngưỡng nằm trong một tệp cấu hình, ghi rõ là phỏng đoán ban đầu, và không chỉnh theo kết quả gần nhất.
