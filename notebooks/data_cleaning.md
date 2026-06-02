# Data Cleaning / Text Preprocessing

## Mục tiêu

Bước này làm sạch dữ liệu review tiếng Việt ở mức cơ bản để chuẩn bị cho các bước phân tích hoặc mô hình hóa sau này.

Dataset chính:

- `data/raw/reviews_accent.csv`

Dataset đầu ra:

- `data/processed/cleaned_reviews.csv`

## Phạm vi

Bước này chỉ xử lý Data Cleaning / Text Preprocessing cơ bản.

Không thực hiện:

- Train model
- EDA nâng cao
- Vector hóa văn bản
- Cân bằng dữ liệu
- Đánh giá mô hình

## Các bước làm sạch

1. Đọc dữ liệu gốc từ `data/raw/reviews_accent.csv`.
2. Kiểm tra số dòng ban đầu.
3. Xóa các dòng có `review` bị trống.
4. Xóa các dòng có `label` bị trống.
5. Xóa các dòng bị duplicate hoàn toàn.
6. Xóa duplicate theo cột `review`.
7. Tạo cột mới `clean_review` từ cột `review`.
8. Chuyển text về chữ thường.
9. Xóa ký tự đặc biệt nhưng vẫn giữ tiếng Việt có dấu.
10. Xóa khoảng trắng thừa.
11. Chuẩn hóa từ viết tắt bằng `data/external/slang_dictionary.csv`.
12. Chuẩn hóa ký tự bị kéo dài, ví dụ `okkkk` thành `ok`, `nhanhhhh` thành `nhanh`.
13. Kiểm tra số dòng trước và sau khi làm sạch.
14. Lưu dữ liệu sạch ra `data/processed/cleaned_reviews.csv`.

## Từ điển slang

File `data/external/slang_dictionary.csv` chứa hai cột:

- `slang`: từ viết tắt hoặc biến thể thường gặp trong review.
- `normalized`: dạng chuẩn hóa tương ứng.

Ví dụ:

- `sp` -> `sản phẩm`
- `ko` -> `không`
- `đc` -> `được`

## Ghi chú

Dữ liệu sau bước này vẫn giữ nguyên các cột gốc `id`, `review`, `rating`, `label` và bổ sung thêm cột `clean_review`.
