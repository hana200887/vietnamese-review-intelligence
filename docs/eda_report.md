# EDA Report

## Mục tiêu EDA

Bước EDA sau Data Cleaning nhằm hiểu rõ hơn dữ liệu review đã được làm sạch trước khi chuyển sang các bước xây dựng đặc trưng hoặc huấn luyện mô hình.

Các mục tiêu chính:

- Kiểm tra lại kích thước và cấu trúc dữ liệu sạch.
- Phân tích phân bố `label`.
- Phân tích phân bố `rating`.
- So sánh mối quan hệ giữa `rating` và `label`.
- Phân tích độ dài review theo từng nhóm nhãn.
- Tìm các từ xuất hiện nhiều nhất trong `clean_review` sau khi loại bỏ stopwords.
- Đánh giá sơ bộ dữ liệu có phù hợp để train model hay không.

## Dữ liệu sử dụng

File dữ liệu chính:

- `data/processed/cleaned_reviews.csv`

Các cột chính:

- `id`: mã định danh review.
- `review`: nội dung review gốc.
- `clean_review`: nội dung review sau bước làm sạch text.
- `rating`: điểm đánh giá.
- `label`: nhãn cảm xúc của review.

File stopwords:

- `data/external/vietnamese_stopwords.txt`

Stopwords được dùng khi đếm top từ để giảm ảnh hưởng của các từ phổ biến nhưng ít mang thông tin phân loại.

## Các phân tích đã làm

- Kiểm tra số dòng, số cột và danh sách cột.
- Hiển thị 5 dòng đầu tiên.
- Thống kê phân bố `label`.
- Vẽ biểu đồ phân bố `label`.
- Thống kê phân bố `rating`.
- Vẽ biểu đồ phân bố `rating`.
- Tạo bảng cross-tab giữa `rating` và `label`.
- Tạo các cột:
  - `review_length`
  - `clean_review_length`
  - `word_count`
- Phân tích độ dài review theo từng label.
- Vẽ biểu đồ độ dài review theo label.
- Đếm top từ xuất hiện nhiều nhất trong toàn bộ `clean_review`.
- Đếm top từ xuất hiện nhiều nhất theo từng label nếu label tồn tại trong dữ liệu.
- Hiển thị một vài review mẫu theo từng label.

## Insight chính

- Dataset sạch có 9599 dòng và 5 cột chính.
- Dữ liệu hiện có hai nhãn: `negative` và `positive`; chưa có nhãn `neutral`.
- Nhãn `negative` chiếm nhiều hơn nhãn `positive`, cho thấy dữ liệu có dấu hiệu mất cân bằng lớp.
- Phân bố rating không đều: rating 1 và rating 5 chiếm tỷ trọng lớn, trong khi rating 4 rất ít.
- Bảng cross-tab giữa `rating` và `label` giúp kiểm tra tính hợp lý giữa điểm đánh giá và nhãn cảm xúc.
- Các cột độ dài review giúp đánh giá liệu review dài/ngắn có khác biệt giữa các nhãn hay không.
- Top từ trong `clean_review` giúp nhận diện các chủ đề và từ khóa thường xuất hiện trong review sau khi đã loại bỏ stopwords.

## Nhận xét về khả năng train model

Dữ liệu hiện tại phù hợp để bắt đầu train model phân loại cảm xúc ở mức cơ bản vì:

- Có cột văn bản đã làm sạch `clean_review`.
- Có nhãn mục tiêu `label`.
- Không còn missing value ở các cột chính.
- Số lượng dòng đủ để thử nghiệm baseline model.

Tuy nhiên cần lưu ý:

- Dữ liệu đang mất cân bằng giữa `negative` và `positive`.
- Không có nhãn `neutral`, nên model ban đầu chỉ nên được xem là bài toán phân loại hai lớp nếu không bổ sung dữ liệu.
- Rating phân bố không đều, đặc biệt rating 4 rất ít.
- Trước khi train model nên tiếp tục kiểm tra chất lượng nhãn, chia train/test hợp lý và đánh giá bằng các metric phù hợp như precision, recall, F1-score.

## Biểu đồ đầu ra

Các biểu đồ được lưu tại `reports/figures/`:

- `label_distribution.png`
- `rating_distribution.png`
- `review_length_by_label.png`
- `word_count_by_label.png`
- `top_words_overall.png`

