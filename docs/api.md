# FastAPI - Vietnamese Review Intelligence API

## API dùng để làm gì?

API cung cấp endpoint để dự đoán **sentiment** (positive/negative) và **aspect** cho review thương mại điện tử Shopee/e-commerce tiếng Việt.

API được xây dựng bằng **FastAPI**, chạy bằng **uvicorn**, và sử dụng prediction module đã train ở các bước trước.

## Cách chạy API

### Cài đặt thư viện

```bash
pip install fastapi uvicorn
```

### Chạy server

```bash
cd vietnamese-review-intelligence
uvicorn api.main:app --reload
```

Server sẽ chạy tại `http://localhost:8000`.

### Các URL quan trọng

| URL | Mô tả |
|-----|--------|
| `http://localhost:8000/` | Thông tin project |
| `http://localhost:8000/docs` | Swagger UI (đề xuất dùng) |
| `http://localhost:8000/redoc` | ReDoc UI |
| `http://localhost:8000/health` | Kiểm tra trạng thái |

## Endpoint `/predict`

### Nhận gì (Request)

**Method**: `POST`

**Content-Type**: `application/json`

```json
{
  "review": "San pham dep, giao hang nhanh, shop nhiệt tình!"
}
```

### Trả gì (Response)

```json
{
  "original_review": "San pham dep, giao hang nhanh, shop nhiệt tình!",
  "clean_review": "san pham dep giao hang nhanh shop nhiet tinh",
  "sentiment": "positive",
  "confidence": 0.8648,
  "aspects": ["giao_hang", "shop_service"]
}
```

### Các trường trong response

| Trường | Kiểu | Mô tả |
|---------|------|--------|
| `original_review` | string | Review gốc nhập vào |
| `clean_review` | string | Review đã được làm sạch |
| `sentiment` | string | Nhãn sentiment: `positive` hoặc `negative` |
| `confidence` | float/null | Độ tin cậy (0.0 - 1.0), null nếu không tính được |
| `aspects` | list[string] | Danh sách aspect phát hiện được |

## Endpoint `/` (Root)

**Method**: `GET`

Trả về thông tin project và trạng thái API.

```json
{
  "name": "Vietnamese Review Intelligence API",
  "version": "1.0.0",
  "description": "API du doan sentiment va aspect cho review Shopee/e-commerce tieng Viet.",
  "status": "running"
}
```

## Endpoint `/health`

**Method**: `GET`

Kiểm tra API có đang hoạt động không.

```json
{
  "status": "healthy",
  "service": "Vietnamese Review Intelligence API"
}
```

## Ví dụ sử dụng API

### Curl

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"review": "Hang loi, dong goi mong, shop khong ho tro"}'
```

### Python (requests)

```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={"review": "San pham dep, giao hang nhanh!"}
)
print(response.json())
```

## Kiến trúc API

```
Client (curl / Postman / Frontend)
    │
    ▼
FastAPI App (api/main.py)
    │
    ├── /               → Health info
    ├── /health        → Health check
    └── /predict       → Prediction
                           │
                           ▼
                      predict_review()
                           │
                    ┌──────┴──────┐
                    ▼             ▼
            TF-IDF Vec     Aspect Detection
            + SVM              Keywords
                    │             │
                    └──────┬──────┘
                           ▼
                     PredictionOutput
```

## CORS

API cho phép tất cả origins (`allow_origins=["*"]`) để có thể gọi từ frontend (Streamlit, React,...) mà không bị lỗi CORS.

## Xử lý lỗi

- Nếu review rỗng hoặc chỉ chứa khoảng trắng → trả về empty response.
- Nếu có lỗi trong quá trình xử lý → trả về error message kèm chi tiết.

## Giới hạn phiên bản này

- Chỉ phân loại 2 nhãn: `positive` và `negative` (không có `neutral`).
- Confidence cho Linear SVM được tính từ softmax của decision score (không phải true probability).
- Không có rate limiting.
- Không có authentication.
