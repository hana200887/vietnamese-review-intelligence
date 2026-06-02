"""
Prediction module - Du doan sentiment va aspect cho review moi.
Load model, vectorizer, goi cac ham tu data_preprocessing.py va aspect_detection.py.
Dung de predict review moi, tra ve sentiment, confidence, aspects.
"""
import csv
from pathlib import Path

import joblib

from data_preprocessing import clean_text, load_slang_dictionary
from aspect_detection import detect_aspects, load_aspect_keywords


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "sentiment_model.pkl"
VECTORIZER_PATH = PROJECT_ROOT / "models" / "tfidf_vectorizer.pkl"
SLANG_PATH = PROJECT_ROOT / "data" / "external" / "slang_dictionary.csv"
ASPECT_KEYWORDS_PATH = PROJECT_ROOT / "data" / "external" / "aspect_keywords.csv"

# Load artifacts một lần khi import module
_model = None
_vectorizer = None
_slang_dict = None
_aspects_dict = None


def _load_artifacts():
    """Load model, vectorizer, slang dict, aspect keywords mot lan."""
    global _model, _vectorizer, _slang_dict, _aspects_dict
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    if _vectorizer is None:
        _vectorizer = joblib.load(VECTORIZER_PATH)
    if _slang_dict is None:
        _slang_dict = load_slang_dictionary(SLANG_PATH)
    if _aspects_dict is None:
        _aspects_dict = load_aspect_keywords(ASPECT_KEYWORDS_PATH)
    return _model, _vectorizer, _slang_dict, _aspects_dict


def predict_review(review_text):
    """
    Du doan sentiment va aspect cho mot review.

    Args:
        review_text: văn bản review gốc (chưa làm sạch).

    Returns:
        Dict chứa:
            - original_review: review gốc
            - clean_review: review đã làm sạch
            - sentiment: nhãn sentiment (positive/negative)
            - confidence: xác suất dự đoán (nếu model hỗ trợ)
            - aspects: danh sách aspect phát hiện được
    """
    if not review_text or not isinstance(review_text, str):
        review_text = ""
    if not review_text.strip():
        return {
            "original_review": review_text,
            "clean_review": "",
            "sentiment": None,
            "confidence": None,
            "aspects": [],
            "error": "Review rong hoac khong hop le.",
        }

    model, vectorizer, slang_dict, aspects_dict = _load_artifacts()

    original = review_text
    cleaned = clean_text(original)
    cleaned = cleaned.split()
    cleaned = normalize_repeated_in_text(cleaned)
    cleaned = " ".join(cleaned)

    cleaned_tfidf = vectorizer.transform([cleaned])
    sentiment = model.predict(cleaned_tfidf)[0]

    confidence = None
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(cleaned_tfidf)[0]
        confidence = float(max(proba))
    elif hasattr(model, "decision_function"):
        score = float(model.decision_function(cleaned_tfidf)[0])
        import math
        exp_pos = math.exp(score)
        exp_neg = math.exp(-score)
        total = exp_pos + exp_neg
        confidence = exp_pos / total

    aspects = detect_aspects(cleaned, aspects_dict)

    return {
        "original_review": original,
        "clean_review": cleaned,
        "sentiment": sentiment,
        "confidence": confidence,
        "aspects": aspects,
        "error": None,
    }


def normalize_repeated_in_text(tokens):
    """Chuan hoa ki tu lap trong danh sach tokens."""
    import re
    result = []
    for token in tokens:
        result.append(re.sub(r"(.)\1{2,}", r"\1", token))
    return result


def predict_batch(reviews):
    """
    Du doan sentiment va aspect cho nhieu review.

    Args:
        reviews: list cac review text.

    Returns:
        List dict ket qua.
    """
    return [predict_review(r) for r in reviews]


def main():
    print("=" * 60)
    print("PREDICTION MODULE - TEST")
    print("=" * 60)

    test_reviews = [
        "San pham dep, giao hang nhanh, shop nhanh, rat hai long!",
        "Hang loi, dong goi mop, shop khong ho tro gi ca.",
        "Binh thuong, dung tam duoc, gia ca hop ly.",
        "Chat luong san pham tuyet voi, dong goi dep, giao hang som!",
        "Hang nhu hinh, khong giong mo ta, mong la mat tien.",
    ]

    for review in test_reviews:
        result = predict_review(review)
        print(f"\nReview: {result['original_review']}")
        print(f"Clean: {result['clean_review']}")
        print(f"Sentiment: {result['sentiment']}")
        print(f"Confidence: {result['confidence']:.4f}" if result['confidence'] else "Confidence: N/A")
        print(f"Aspects: {result['aspects']}")

    print("\n" + "=" * 60)
    print("HOAN TAT PREDICTION TEST")
    print("=" * 60)


if __name__ == "__main__":
    main()
