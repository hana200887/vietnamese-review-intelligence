# Streamlit Dashboard

## Dashboard dùng để làm gì?

Dashboard trực quan hóa dữ liệu review và cho phép dự đoán sentiment cho review mới. Đây là công cụ demo để:

- Hiểu phân bố dữ liệu review.
- Trực quan hóa KPI và biểu đồ.
- Test nhanh model dự đoán sentiment.
- Trình bày kết quả phân tích cho người khác.

## Các biểu đồ trả lời câu hỏi gì?

### KPI Cards (Tổng quan)

| KPI | Ý nghĩa |
|-----|---------|
| **Tổng số Review** | Tổng lượng review trong dataset |
| **Rating trung bình** | Điểm đánh giá trung bình của sản phẩm |
| **Positive** | Số lượng review tích cực |
| **Số Aspect** | Số loại aspect được phát hiện |

### Biểu đồ Sentiment (Pie chart)

- Trả lời: Tỷ lệ review positive vs negative là bao nhiêu?
- Màu xanh = positive, màu đỏ = negative.

### Biểu đồ Rating (Bar chart)

- Trả lời: Rating phân bố như thế nào? Có nhiều 5 sao không?
- Trục X = rating (1-5), trục Y = số lượng.

### Biểu đồ Aspect (Horizontal bar chart)

- Trả lời: Aspect nào xuất hiện nhiều nhất? Khách hàng quan tâm đến điều gì nhất?
- Các aspect: giao_hang, dong_goi, chat_luong, gia_ca, shop_service,...

### Biểu đồ Top Words

- Trả lời: Từ nào xuất hiện nhiều nhất trong reviews?
- Giúp hiểu ngôn ngữ dùng trong reviews.

## Phần Prediction hoạt động như thế nào?

1. Người dùng nhập review vào ô text.
2. Nhấn nút "Dự đoán".
3. Dashboard gọi `predict_review()` từ `src/predict.py`.
4. Pipeline:
   - Text được làm sạch (`clean_text`).
   - Chuyển thành TF-IDF vector.
   - Model Linear SVM dự đoán sentiment.
   - Aspect detection tìm các aspect liên quan.
5. Hiển thị:
   - **Sentiment**: positive (xanh) hoặc negative (đỏ).
   - **Confidence**: độ tin cậy (0-100%).
   - **Aspects**: danh sách aspect được phát hiện.
   - **Clean review**: text đã được làm sạch.

## Cách chạy Dashboard

```bash
cd vietnamese-review-intelligence
streamlit run dashboard/app.py
```

Dashboard sẽ mở tại `http://localhost:8501`.

## Cấu trúc Dashboard

```
dashboard/
├── app.py          # File chính chứa toàn bộ UI
└── (chạy từ thư mục gốc project)
```

## Tính năng chính

| Tính năng | Mô tả |
|-----------|--------|
| KPI Cards | Hiển thị tổng quan số liệu |
| Filters | Lọc theo sentiment, rating, aspect |
| Sentiment Pie | Biểu đồ tròn phân bố sentiment |
| Rating Bar | Biểu đồ cột phân bố rating |
| Aspect Bar | Biểu đồ cột ngang phân bố aspect |
| Top Words | Từ xuất hiện nhiều nhất |
| Review Prediction | Nhập review mới để dự đoán |
| Sample Table | Xem mẫu review trong dataset |

## Giới hạn phiên bản này

- Dashboard chạy cục bộ (không deploy lên cloud).
- Biểu đồ không tương tác (chỉ xem).
- Không có phân trang cho dataset lớn.
- Không có dark mode.
