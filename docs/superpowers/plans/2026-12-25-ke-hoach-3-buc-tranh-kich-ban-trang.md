# Kế hoạch 3: bức tranh thế giới, kịch bản và trang app

**Mục tiêu:** từ kho nghiên cứu, viết ra bức tranh thế giới và năm kịch bản có xác suất, có dấu hiệu kiểm được; mỗi tuần dựng lại trang app từ nội dung trong repo.

**Bản thiết kế:** `docs/superpowers/specs/2026-12-24-macrostudy-design.md`, mục 5.1, 5.2, 9, 10.

- [x] **1. Khuôn và lệnh `kich-ban`** (`macrostudy/kichban.py`). Câu có số phải có mã nguồn chứa đúng số đó. Xác suất theo bước 5, tổng 100, đổi tối đa 10 điểm trừ khi có dấu hiệu đã xảy ra. Kịch bản hỏng thì `ket-luan` tính là thiếu. Tệp kịch bản đã commit chỉ được thêm bản mới.
- [x] **2. Bức tranh và kịch bản đầu tiên** (`buctranh/`, `kichban/`, `docs/research/kich-ban/`). Có một lượt soát độc lập. Sửa lớn nhất sau soát: thêm kịch bản kinh tế hoặc chứng khoán gãy, vì bản nháp xếp cả suy thoái vào kịch bản dễ xảy ra nhất.
- [x] **3. Lệnh `trang`** (`macrostudy/trang.py`, `macrostudy/nhantrang.py`, `trang/`). Trang chủ theo mục 9 của bản thiết kế, bản đồ nối các thẻ. Trang chỉ dùng nội dung công khai trong repo.
- [x] **4. Hướng dẫn chạy hằng tuần** (`CLAUDE.md`): bản tin, xem lại kịch bản, dựng và cập nhật trang.

Kế hoạch riêng của chủ app (loại A, B ở mục 5.3) làm ngoài repo.

## Chưa làm

- Chấm kịch bản sau 30/6/2027: hiện phiên chấm phải tự đối chiếu với `dinh_nghia`.
- Số thất nghiệp và VN-Index quá khứ dùng cho mức nền mới tới 1/2025 và 4/2017; có số dài hơn thì tính lại.
- Thẻ cho vàng: bảng "nếu xảy ra" đang nói rõ là chưa có.
