# Aspect Detection

## Mục tiêu

Bước này nhận diện các **khía cạnh (aspect)** trong review tiếng Việt từ Shopee/e-commerce.

Mục tiêu chính:

- Đọc aspect keywords từ `data/external/aspect_keywords.csv`.
- Viết hàm `detect_aspects()` nhận diện aspect trong review.
- Mỗi review có thể chứa nhiều aspect.
- Nếu không phát hiện được aspect nào thì trả về "khac".
- Áp dụng cho toàn bộ dataset.
- Lưu dataset mới vào `data/processed/final_reviews.csv`.

## Aspect Detection là gì?

**Aspect Detection** (nhận diện khía cạnh) = xác định xem review đề cập đến những khía cạnh nào của sản phẩm/dịch vụ.

Ví dụ:
- Review: "Sản phẩm đẹp nhưng giao hàng quá chậm"
- Aspects: `chat_luong`, `giao_hang`

Trong thương mại điện tử, các aspect phổ biến gồm: giao hàng, đóng gói, chất lượng sản phẩm, giá cả, dịch vụ shop, bảo hành,...

## Vì sao dùng Keyword Rule trước?

### Ưu điểm

- **Dễ triển khai**: Không cần train model, chỉ cần danh sách từ khóa.
- **Chạy nhanh**: O(n) với n là số review, không cần tính toán phức tạp.
- **Dễ hiểu**: Có thể giải thích kết quả bằng từ khóa nào match.
- **Không cần dữ liệu train**: Không cần có nhãn aspect cho từng review.
- **Phù hợp baseline**: Cho kết quả nhanh để làm mốc so sánh.

### Nhược điểm

- **Phụ thuộc từ điển**: Không nhận diện được từ mới/chưa có trong từ điển.
- **Không hiểu ngữ cảnh**: "không thích" có thể bị nhầm với từ tích cực.
- **Không phân biệt được ý kiến**: Câu "giao hàng không nhanh" có chứa keyword "nhanh" nhưng thực tế là negative.
- **Keyword trùng lặp**: Một số keyword có thể thuộc nhiều aspect.

### Khi nào nên dùng model nâng cao?

- Khi cần phân biệt ý kiến tích cực/tiêu cực cho từng aspect (Aspect-Level Sentiment).
- Khi cần nhận diện aspect mới không có trong từ điển.
- Khi dữ liệu đủ lớn để train model supervised (ví dụ PhoBERT cho NER/tagging).

## Các nhóm Aspect trong project

Project định nghĩa **8 nhóm aspect** + 1 nhóm "khac":

| Aspect | Mô tả | Ví dụ keyword |
|--------|--------|---------------|
| `giao_hang` | Vận chuyển, tốc độ giao hàng | giao hàng, nhanh, chậm, ship |
| `dong_goi` | Cách đóng gói sản phẩm | đóng gói, móp, rách, vỡ |
| `chat_luong` | Chất lượng sản phẩm | chất lượng, tốt, xấu, hỏng |
| `gia_ca` | Giá cả sản phẩm | giá, rẻ, mắc, đắt |
| `shop_service` | Dịch vụ của shop | shop, hỗ trợ, tư vấn, nhiệt tình |
| `bao_hanh` | Bảo hành và đổi trả | bảo hành, đổi trả, hoàn tiền |
| `sai_mo_ta` | Sản phẩm không đúng mô tả | sai mô tả, không giống hình |
| `hang_gia` | Nghi vấn hàng giả/hàng kém chất lượng | hàng giả, hàng nhái |
| `khac` | Không phát hiện được aspect cụ thể | - |

## Kết quả phân tích

### Phân bố Aspect trong toàn bộ dataset (9599 review)

| Aspect | Số lượng | Tỷ lệ |
|--------|----------|-------|
| giao_hang | 4263 | 44.4% |
| chat_luong | 4073 | 42.4% |
| dong_goi | 4008 | 41.8% |
| shop_service | 2797 | 29.1% |
| gia_ca | 1836 | 19.1% |
| khac | 1492 | 15.5% |
| sai_mo_ta | 897 | 9.3% |
| bao_hanh | 161 | 1.7% |
| hang_gia | 144 | 1.5% |

**Nhận xét:**
- **Aspect phổ biến nhất**: `giao_hang` (44.4%) - Nhiều người quan tâm đến tốc độ giao hàng.
- **Aspect tiếp theo**: `chat_luong` (42.4%) và `dong_goi` (41.8%) - Chất lượng và đóng gói cũng rất được quan tâm.
- **Review negative tập trung vào**: `dong_goi` (2467) và `giao_hang` (2462) - Hai vấn đề lớn nhất trong các review tiêu cực.

## Output của bước này

| File | Mô tả |
|------|-------|
| `data/processed/final_reviews.csv` | Dataset đầy đủ với cột aspect |
| `reports/figures/aspect_distribution.png` | Biểu đồ phân bố aspect |

Cột `aspect` trong `final_reviews.csv` chứa danh sách aspect ngăn cách bằng dấu chấm phẩy (;).

## Phạm vi chưa thực hiện

- Aspect-Level Sentiment (xác định sentiment riêng cho từng aspect)
- PhoBERT cho Named Entity Recognition aspect
- Phân tích aspect theo thời gian
