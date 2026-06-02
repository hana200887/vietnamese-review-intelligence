# Data Understanding

## Mục tiêu của bước này

Bước Data Understanding nhằm giúp nắm được đặc điểm cơ bản của bộ dữ liệu review tiếng Việt trước khi đi sang các bước làm sạch dữ liệu, xây dựng đặc trưng hoặc huấn luyện mô hình.

Trong giai đoạn này, mục tiêu chính là:

- Xác nhận cấu trúc dữ liệu đầu vào.
- Kiểm tra số lượng bản ghi và số lượng trường dữ liệu.
- Quan sát kiểu dữ liệu của từng cột.
- Phát hiện giá trị thiếu.
- Phát hiện dữ liệu trùng lặp.
- Kiểm tra phân bố của `rating` và `label`.
- Đọc một số ví dụ review thực tế theo từng nhãn để hiểu nội dung dữ liệu.

## Ý nghĩa các cột

- `id`: Mã định danh của review hoặc bản ghi.
- `review`: Nội dung văn bản review của người dùng.
- `rating`: Điểm đánh giá, thường theo thang 1 đến 5.
- `label`: Nhãn cảm xúc hoặc phân loại tổng quát của review, ví dụ `positive`, `negative`, hoặc các nhãn khác nếu có trong dữ liệu.

## Lý do chọn file có dấu

Dataset chính trong bước này là `data/raw/reviews_accent.csv`.
## Phạm vi của bước này

Chỉ dừng ở mức tìm hiểu và kiểm tra dữ liệu ban đầu.

Không thực hiện:

- Huấn luyện mô hình
- Tiền xử lý sâu
- Cân bằng dữ liệu
- Vector hóa văn bản
- Đánh giá mô hình
