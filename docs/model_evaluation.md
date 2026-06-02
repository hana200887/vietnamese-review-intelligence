# Model Evaluation

## Mục tiêu

Bước này đánh giá chi tiết **sentiment model** (Linear SVM) đã được train ở bước trước.

Mục tiêu chính:

- Load model và vectorizer từ thư mục `models/`.
- Dự đoán trên tập test (chia 80/20, random_state=42, giống bước train).
- Tính các chỉ số: accuracy, precision, recall, F1-score.
- Vẽ và lưu confusion matrix.
- Phân tích lỗi dự đoán sai.
- Nhận xét model có đủ dùng cho demo không.

## Các chỉ số đánh giá

### Accuracy

**Accuracy** (độ chính xác) = số dự đoán đúng / tổng số dự đoán.

```
Accuracy = (TP + TN) / (TP + TN + FP + FN)
```

- **Ưu điểm**: Dễ hiểu, dễ tính.
- **Nhược điểm**: Không phù hợp khi dữ liệu mất cân bằng nghiêm trọng. Nếu 95% là positive, model đoán toàn positive sẽ có 95% accuracy nhưng không hữu ích.

### Precision

**Precision** (độ chính xác dương tính) = trong số các mẫu model dự đoán là positive, bao nhiêu đúng.

```
Precision (positive) = TP / (TP + FP)
```

- Precision cao nghĩa là khi model nói "positive", thường đúng.
- Ví dụ: Precision positive = 0.93 → 93% trong số các review được dự đoán là positive thực sự là positive.

### Recall

**Recall** (độ phủ) = trong số các mẫu thực sự là positive, model phát hiện được bao nhiêu.

```
Recall (positive) = TP / (TP + FN)
```

- Recall cao nghĩa là model không bỏ sót nhiều positive.
- Ví dụ: Recall positive = 0.91 → 91% các review positive thực tế được nhận ra.

### F1-Score

**F1-score** = trung bình điều hòa (harmonic mean) giữa precision và recall.

```
F1 = 2 * (Precision * Recall) / (Precision + Recall)
```

- F1 cân bằng giữa precision và recall.
- Khi cần so sánh nhiều model cùng lúc, F1 là metric tổng hợp tốt hơn accuracy.

**Macro F1** = trung bình F1 của từng label.

**Weighted F1** = trung bình F1 có trọng số theo số lượng mẫu của mỗi label.

### Confusion Matrix

**Confusion Matrix** (ma trận nhầm lẫn) = bảng thể hiện model dự đoán đúng/sai với từng label.

|  | Pred Negative | Pred Positive |
|--|--------------|--------------|
| **Actual Negative** | TN (True Negative) | FP (False Positive) |
| **Actual Positive** | FN (False Negative) | TP (True Positive) |

- **TN (1144)**: Review negative, model đoán đúng là negative.
- **FP (49)**: Review negative nhưng model đoán sai thành positive.
- **FN (65)**: Review positive nhưng model đoán sai thành negative.
- **TP (662)**: Review positive, model đoán đúng là positive.

## Kết quả đánh giá

### Kết quả tổng quát

| Chỉ số | Giá trị |
|--------|---------|
| **Accuracy** | 94.06% |
| **Macro Precision** | 0.94 |
| **Macro Recall** | 0.93 |
| **Macro F1** | 0.94 |

### Classification Report

| Label | Precision | Recall | F1-Score | Support |
|-------|----------|--------|----------|---------|
| negative | 0.95 | 0.96 | 0.95 | 1193 |
| positive | 0.93 | 0.91 | 0.92 | 727 |
| macro avg | 0.94 | 0.93 | 0.94 | 1920 |
| weighted avg | 0.94 | 0.94 | 0.94 | 1920 |

### Confusion Matrix

|  | Pred Negative | Pred Positive |
|--|--------------|--------------|
| **Actual Negative** | 1144 | 49 |
| **Actual Positive** | 65 | 662 |

## Phân tích lỗi dự đoán

Tổng số lỗi: **114 / 1920 (5.94%)**

### Phân loại lỗi

| Loại lỗi | Số lượng | Mô tả |
|----------|----------|--------|
| False Negative (FN) | 65 | Người dùng positive, model đoán negative |
| False Positive (FP) | 49 | Người dùng negative, model đoán positive |

### Nguyên nhân lỗi phổ biến

1. **Review xen tiếng Anh**: Một số review có cả tiếng Việt và tiếng Anh, vector TF-IDF chỉ học trên tiếng Việt nên khó xử lý.
2. **Review có biểu cảm phức tạp**: Review vừa khen vừa chê cùng lúc (ví dụ: "đẹp nhưng giao chậm").
3. **Review ngắn**: Review quá ngắn (< 5 từ) không có đủ ngữ cảnh để phân loại.
4. **Slang/tiếng địa phương**: Từ lóng chưa có trong từ điển slang.

## Model có đủ dùng cho demo không?

**Có.** Model đạt 94.06% accuracy với tỷ lệ lỗi chỉ 5.94%, phù hợp để:

- Demo trên Streamlit dashboard.
- Cung cấp API qua FastAPI.
- Làm baseline so sánh với PhoBERT.

**Hạn chế cần lưu ý:**

- Chưa có nhãn `neutral` (trung lập) - rating 3 được gán either positive/negative.
- Model chỉ phân loại 2 nhãn: positive và negative.
- Các review có ngôn ngữ phức tạp vẫn có thể bị sai.

## File artifacts

| File | Mô tả |
|------|-------|
| `reports/figures/confusion_matrix.png` | Biểu đồ confusion matrix |
| `reports/error_analysis.csv` | Danh sách các review bị dự đoán sai |
