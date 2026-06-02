# Prediction Module

## Mục tiêu

Module dự đoán sentiment và aspect cho review mới, được sử dụng bởi FastAPI và Streamlit dashboard.

## Prediction Pipeline

Pipeline dự đoán gồm các bước:

```
Review gốc (raw text)
    │
    ▼
[1] clean_text()        ─── Loại bỏ ký tự đặc biệt, chữ thường, khoảng trắng thừa
    │
    ▼
[2] normalize_repeated  ─── Chuẩn hóa ký tự lặp (okkkk → ok)
    │
    ▼
[3] TF-IDF Vectorizer   ─── Chuyển text thành vector số (5000 features)
    │
    ▼
[4] Sentiment Model     ─── Linear SVM dự đoán positive/negative
    │
    ▼
[5] Confidence Score    ─── Tính confidence từ decision_function
    │
    ▼
[6] detect_aspects()    ─── Keyword matching để tìm aspects
    │
    ▼
Kết quả: {original_review, clean_review, sentiment, confidence, aspects}
```

## Tại sao phải clean text trước khi predict?

1. **Vectorizer đã được fit** trên dữ liệu đã làm sạch. Nếu đưa text thô (hoa, ký tự đặc biệt, slang) vào, vectorizer không hiểu được.

2. **TF-IDF hoạt động dựa trên từ vựng đã fit**: Vectorizer đã học 5000 từ/cụm từ từ `clean_review`. Text thô có thể chứa từ không có trong từ vựng.

3. **Đảm bảo consistency**: Khi train và khi predict đều dùng cùng preprocessing pipeline, kết quả mới đáng tin cậy.

## Model và Vectorizer được dùng như thế nào?

```python
# Load artifacts
model = joblib.load("models/sentiment_model.pkl")     # Linear SVM
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")  # TF-IDF (5000 features, ngram 1-2)

# Transform text mới bằng vectorizer đã fit
cleaned_tfidf = vectorizer.transform([cleaned_text])

# Predict
sentiment = model.predict(cleaned_tfidf)[0]
```

**Lưu ý quan trọng**: Phải dùng đúng `tfidf_vectorizer.pkl` đã được fit trên tập train. Không được fit lại vectorizer trên dữ liệu mới.

## Confidence Score (Độ tin cậy)

Linear SVM không có `predict_proba()` như Logistic Regression. Confidence được tính bằng softmax của decision score:

```python
score = model.decision_function(cleaned_tfidf)[0]  # giá trị thực (raw score)
exp_pos = exp(score)
exp_neg = exp(-score)
confidence = exp_pos / (exp_pos + exp_neg)
```

- Confidence > 0.5 → model tin tưởng label đó.
- Confidence càng gần 0.5 → model càng không chắc chắn.

## Aspect Detection hoạt động ra sao?

Aspect detection dùng **keyword matching** đơn giản:

1. Load `aspect_keywords.csv` → dict `{aspect: [keywords]}`
2. Với mỗi review đã clean:
   - Duyệt qua các aspect và keywords
   - Nếu keyword xuất hiện trong review → thêm aspect vào kết quả
3. Nếu không có aspect nào → trả về `["khac"]`

```python
def detect_aspects(text, aspects_dict):
    text_lower = text.lower()
    found_aspects = []
    for aspect, keywords in aspects_dict.items():
        for keyword in keywords:
            if keyword in text_lower:
                found_aspects.append(aspect)
                break
    return found_aspects or ["khac"]
```

## Hàm chính

### `predict_review(review_text)`

Dự đoán cho một review.

```python
from src.predict import predict_review

result = predict_review("San pham dep, giao hang nhanh!")
print(result)
# {
#     'original_review': 'San pham dep, giao hang nhanh!',
#     'clean_review': 'san pham dep giao hang nhanh',
#     'sentiment': 'positive',
#     'confidence': 0.8648,
#     'aspects': ['giao_hang', 'shop_service'],
#     'error': None
# }
```

### `predict_batch(reviews)`

Dự đoán cho nhiều review.

```python
from src.predict import predict_batch

results = predict_batch([
    "San pham dep!",
    "Hang loi, khong tot.",
    "Binh thuong."
])
```

## Ví dụ kết quả

| Review | Sentiment | Confidence | Aspects |
|--------|-----------|------------|---------|
| "Sản phẩm đẹp, giao hàng nhanh" | positive | 0.86 | giao_hang, shop_service |
| "Hàng lỗi, đóng gói móp" | negative | 0.48 | dong_goi, shop_service |
| "Bình thường, dùng tạm được" | negative | 0.09 | gia_ca |
| "Chất lượng tuyệt vời" | positive | 0.79 | chat_luong, giao_hang |

## File artifacts

| File | Mô tả |
|------|-------|
| `src/predict.py` | Module dự đoán |
| `src/data_preprocessing.py` | Hàm clean text |
| `src/aspect_detection.py` | Hàm detect aspects |
