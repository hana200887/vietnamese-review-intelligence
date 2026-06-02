# Baseline Sentiment Model

## Mục tiêu

Bước này xây dựng baseline sentiment model cho project **Vietnamese Review Intelligence Platform**.

Mục tiêu chính:

- Đọc dữ liệu sạch từ `data/processed/cleaned_reviews.csv`.
- Sử dụng `clean_review` làm input text.
- Sử dụng `label` làm nhãn cần dự đoán.
- Chuyển text thành vector số bằng TF-IDF.
- Train 3 model baseline: Logistic Regression, Naive Bayes, Linear SVM.
- So sánh các model bằng accuracy, precision, recall, F1-score.
- Chọn model tốt nhất theo macro F1.
- Lưu model, vectorizer và bảng so sánh.

## Baseline model là gì?

Baseline model là model đơn giản nhất dùng để làm mốc so sánh. Trước khi dùng các model phức tạp (như deep learning, transformer), ta cần một model đơn giản chạy nhanh, dễ hiểu để biết rằng các model phức tạp hơn thực sự cải thiện kết quả.

## Vì sao dùng TF-IDF?

Model machine learning truyền thống không đọc trực tiếp được text. TF-IDF giúp chuyển văn bản thành vector số.

**TF-IDF** (Term Frequency - Inverse Document Frequency) = TF × IDF

- **TF (Term Frequency)**: tần suất từ xuất hiện trong một review.
- **IDF (Inverse Document Frequency)**: mức độ quan trọng của từ đó trong toàn bộ dataset. Từ xuất hiện ở nhiều review sẽ có IDF thấp hơn.

TF-IDF phù hợp cho baseline vì:

- Dễ triển khai.
- Chạy nhanh.
- Hoạt động tốt với nhiều bài toán phân loại văn bản.
- Giúp biểu diễn từ quan trọng hơn trong review.
- Không cần mô hình ngôn ngữ phức tạp ở bước baseline.

**Thông số TF-IDF trong project:**

| Tham số | Giá trị | Ý nghĩa |
|---------|---------|---------|
| `max_features` | 5000 | Giới hạn tối đa 5000 features (từ/cụm từ) |
| `ngram_range` | (1, 2) | Unigrams (1 từ) + Bigrams (2 từ liền kề) |

## Vì sao dùng Logistic Regression, Naive Bayes và Linear SVM?

### Logistic Regression

- **Ưu điểm**: Train nhanh, dễ hiểu, dễ diễn giải, hoạt động ổn định với TF-IDF.
- **Nhược điểm**: Giả định tính tuyến tính giữa features và log-odds của nhãn.
- **Phù hợp khi**: Cần model nhanh, dễ debug, làm baseline tin cậy.

### Naive Bayes (MultinomialNB)

- **Ưu điểm**: Train rất nhanh, hoạt động tốt với sparse vectors (TF-IDF), ít bị overfitting.
- **Nhược điểm**: Giả định các features độc lập (naive assumption), thường cho kết quả thấp hơn các model khác.
- **Phù hợp khi**: Cần model nhanh nhất, làm baseline tham khảo.

### Linear SVM (LinearSVC)

- **Ưu điểm**: Tìm hyperplane phân cách tối ưu, thường cho kết quả cao nhất trong các model tuyến tính, xử lý tốt high-dimensional sparse vectors (TF-IDF).
- **Nhược điểm**: Chậu hơn Logistic Regression, cần chọn regularization parameter C.
- **Phù hợp khi**: Cần model có độ chính xác cao nhất trong các model truyền thống.

## Input và output của model

**Input:**
- Một hoặc nhiều review đã được làm sạch tương tự cột `clean_review`.
- Text phải được transform bằng đúng `tfidf_vectorizer.pkl` trước khi đưa vào model.

**Output:**
- Nhãn sentiment dự đoán: `positive` hoặc `negative`.

**Artifacts được lưu:**

| File | Mô tả |
|------|-------|
| `models/sentiment_model.pkl` | Model Linear SVM đã train |
| `models/tfidf_vectorizer.pkl` | TF-IDF vectorizer đã fit |
| `reports/model_comparison.csv` | Bảng so sánh 3 model |

## Kết quả so sánh các model

| Model | Accuracy | Macro F1 | Weighted F1 |
|-------|----------|----------|-------------|
| **Linear SVM** | **0.9406** | **0.9366** | **0.9405** |
| Logistic Regression | 0.9318 | 0.9269 | 0.9315 |
| Naive Bayes | 0.9240 | 0.9195 | 0.9241 |

**Model tốt nhất: Linear SVM**

Với dữ liệu hiện tại, **Linear SVM** đạt kết quả tốt nhất trên tất cả các metric:

- Accuracy: 94.06%
- Macro F1: 93.66%
- Weighted F1: 94.05%

Đây là mốc baseline để so sánh với các hướng cải thiện sau (ví dụ PhoBERT).

## Phạm vi chưa thực hiện

Chưa thực hiện:

- PhoBERT hoặc các transformer model khác cho Vietnamese NLP
- API dự đoán sentiment
- Dashboard trực quan
- Tối ưu hyperparameter nâng cao
