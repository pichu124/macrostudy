# Chỗ phải sửa khi có văn bản và số liệu đầu năm 2027

Lập ngày 28/12/2026. Bản hướng dẫn cho phiên sửa kho, không phải bài đọc.

## Cách làm chung

1. Tìm văn bản gốc trước: xaydungchinhsach.chinhphu.vn, vanban.chinhphu.vn, Công báo; của Mỹ là Công báo Liên bang (dữ liệu API) và whitehouse.gov nếu mở được. Chỉ thấy báo nêu thì ghi "chưa xác nhận".
2. Sửa sự kiện và bằng chứng trước, rồi tới thẻ, trang nước, bài dài, bài ngành, lịch, trang giá xăng.
3. Câu "từ 1/1 sẽ" đổi thành "từ 1/1 đã" chỉ khi có văn bản, hoặc khi văn bản cũ đã hết hạn mà không ai kéo dài. Không thấy thì viết "chưa thấy", kèm ngày xem.
4. Số tính theo phương án đề xuất phải tính lại theo mức đã ký, không giữ số cũ bên cạnh chữ "đã ký".
5. `buctranh/` và `kichban/` không sửa tệp cũ, viết tệp mới mang ngày hôm đó.

## Thuế giá trị gia tăng 8% về 10%

Sự kiện `vn-gtgt-8-nq204`. Mã đang dùng: `tang-truong-ban-le/t52, t53`, `chi-phi-gia-thuc-pham/p62`, `ho-gia-dinh-mam-non/h55`, `no-cong-my-gia-dien/y90`.

- Thẻ: `tang-truong-ban-le/the-29`, `chi-phi-gia-thuc-pham/the-18`, `ho-gia-dinh-mam-non/the-13`, `gia-xang-cpi/the-03`, `no-cong-my-gia-dien/the-35`.
- Bài: `bai-gia-dinh-mam-non`, `nuoc-viet-nam`.
- Ngành: cả sáu bài `nganh-*`. Mục "Điều gì làm bài này sai" của quán ăn và bán lẻ còn câu "tới hôm nay chưa thấy".
- Nếu phút cuối mức 8% được kéo dài: các ví dụ tính tiền ở quán ăn, bán lẻ, du lịch, xây dựng phải tính lại, không chỉ sửa câu chữ.

## Thuế xăng dầu

**Đã làm tối 31/12/2026** theo Nghị quyết 54/2026/NQ-CP (sự kiện `vn-xang-dau-nq54`, mã `gia-xang-cpi/x72` tới `x77`). Ngày 1/1 đã đổi giai đoạn sang `co_hieu_luc`. Danh sách dưới đây dùng lại cho mốc 31/3/2027.

Sự kiện `vn-xang-dau-nq43`, `vn-xang-nq45`, `vn-xang-dau-du-thao-2027`. Mã đang dùng: `gia-xang-cpi/x25, x26, x61, x62`.

- Trang giá xăng: `trang/khuon.html`, phần `v-xang-2027` (tiêu đề, ngày xem, ba cột so sánh) và `trang/xang-2026.json`.
- Thẻ: `gia-xang-cpi/the-02, the-03, bai-gia-ca`, `chi-phi-gia-thuc-pham/the-18`, `cuoc-bien-fdi`.
- Bài: `bai-trung-dong-dau`, `bai-gia-dinh-mam-non`, `nuoc-viet-nam`.
- Ngành: vận tải (chỗ chịu nặng nhất, có ví dụ tính tiền theo diesel), quán ăn, xây dựng, du lịch (cả nhiên liệu bay).

## Thuế Mỹ với đồ gỗ

Sự kiện `us-232-do-go`. Mã đang dùng: `xuat-khau-my/e16, e17`, `tieu-dung-nha-o-my/d42, d43, d44`.

- Thẻ: `xuat-khau-my/the-09`, `tieu-dung-nha-o-my/the-23`.
- Bài: `bai-thuong-mai-my-viet`, `nuoc-my` (có ba chỗ), mốc trong `lich/moc.yaml`.
- Năm trước Mỹ hoãn vào đúng ngày cuối, nên phải xem lại sau 1/1.

## Các mốc khác cùng ngày hoặc ngay sau

- Quy định chuyển tiếp cho hộ kinh doanh theo Luật 33/2026: `nuoc-viet-nam/vn22, vn42`, `nganh-quan-an/qa30`, `nganh-ban-le-qua-mang/bl29`. Tới 28/12 mới thấy dự thảo.
- Hạn châu Âu về phá rừng ngày 30/12/2026: `nganh-nong-san-xuat-khau`, `nuoc-khu-vuc-euro`. Ngày 1/1 chưa mở được văn bản EU, hai bài đang ghi là chưa chắc.
- Philippines có đánh thêm thuế gạo không: `nganh-nong-san-xuat-khau`.
- Lương tối thiểu, thuế bia, thuế nước ngọt từ 1/1: đã ký, chỉ đổi cách nói từ "sắp" sang "đang".

## Khi dự báo được chấm

Lần chấm đầu là 3/1/2027 (giá tiêu dùng, tăng trưởng quý 4), rồi 9/1 và 13/1. Lời giải thích nằm ở `dubao/giai-thich.yaml`, khuôn ở `CLAUDE.md`.

| Dự báo về | Sai nhiều thì xem lại |
|---|---|
| Giá tiêu dùng Việt Nam | `gia-xang-cpi`, `chi-phi-gia-thuc-pham`, `bai-gia-dinh-mam-non` |
| Tăng trưởng, bán lẻ Việt Nam | `tang-truong-ban-le`, `nuoc-viet-nam` |
| Dầu Brent | `gia-dau-the-gioi`, `bai-trung-dong-dau`, kịch bản |
| Lãi suất Fed, lợi suất Mỹ, USD | `fed-va-usd`, `bai-fed-usd` |
| Giá tiêu dùng, việc làm, thất nghiệp Mỹ | `nuoc-my`, `tieu-dung-nha-o-my` |
| Tỷ giá, lãi gửi | `ty-gia-usd-vnd`, `lai-suat-viet-nam`, `bai-tien-ty-gia` |
| VN-Index, xuất khẩu, PMI | thẻ cùng tên, `bai-thuong-mai-my-viet` |

Một lần sai chưa đủ để đổi mối quan hệ trong thẻ. Chỉ sửa thẻ khi thấy được bước nào trong lập luận sai, hoặc khi sai cùng một chiều nhiều lần.
