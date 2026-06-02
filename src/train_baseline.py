"""
Train baseline sentiment model.
Huấn luyện model phân loại sentiment (positive/negative) bằng TF-IDF.
So sánh 3 model: Logistic Regression, Naive Bayes, Linear SVM.
Chọn model tốt nhất dựa trên macro F1 và weighted F1.
Lưu model, vectorizer và bảng so sánh kết quả.
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_reviews.csv"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODEL_PATH = MODELS_DIR / "sentiment_model.pkl"
VECTORIZER_PATH = MODELS_DIR / "tfidf_vectorizer.pkl"
MODEL_COMPARISON_PATH = REPORTS_DIR / "model_comparison.csv"


def load_dataset(path=DATA_PATH):
    """Đọc dữ liệu sạch và loại bỏ dòng thiếu text hoặc label."""
    df = pd.read_csv(path)
    df = df.dropna(subset=["clean_review", "label"]).copy()
    df = df[df["clean_review"].astype(str).str.strip().ne("")]
    df = df[df["label"].astype(str).str.strip().ne("")]
    return df


def should_stratify(y):
    """Dùng stratify khi mỗi label có ít nhất 2 mẫu."""
    return y.value_counts().min() >= 2


def train_all_models(X_train_tfidf, X_test_tfidf, y_train, y_test):
    """Huấn luyện và so sánh 3 model baseline: Logistic Regression, Naive Bayes, Linear SVM."""
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Naive Bayes": MultinomialNB(),
        "Linear SVM": LinearSVC(max_iter=2000, random_state=42),
    }

    results = []

    for name, model in models.items():
        model.fit(X_train_tfidf, y_train)
        y_pred = model.predict(X_test_tfidf)

        accuracy = accuracy_score(y_test, y_pred)
        macro_f1 = f1_score(y_test, y_pred, average="macro")
        weighted_f1 = f1_score(y_test, y_pred, average="weighted")

        results.append({
            "model": name,
            "accuracy": accuracy,
            "macro_f1": macro_f1,
            "weighted_f1": weighted_f1,
            "fitted_model": model,
        })

        print(f"\n{'=' * 50}")
        print(f"Model: {name}")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Macro F1: {macro_f1:.4f}")
        print(f"Weighted F1: {weighted_f1:.4f}")

    return results


def select_best_model(results):
    """Chọn model tốt nhất dựa trên macro F1, nếu bằng nhau thì dùng weighted F1."""
    best = max(results, key=lambda x: (x["macro_f1"], x["weighted_f1"]))
    return best


def save_comparison_csv(results, output_path):
    """Lưu bảng so sánh các model ra CSV (bỏ cột fitted_model trước khi lưu)."""
    rows = []
    for r in results:
        row = {k: v for k, v in r.items() if k != "fitted_model"}
        rows.append(row)
    df = pd.DataFrame(rows)
    df = df.sort_values("macro_f1", ascending=False).reset_index(drop=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df.drop(columns=["fitted_model"], errors="ignore").to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"\nĐã lưu bảng so sánh model tại: {output_path}")
    return df


def save_best_model(model, vectorizer):
    """Lưu model và vectorizer tốt nhất."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"Đã lưu best model tại: {MODEL_PATH}")
    print(f"Đã lưu vectorizer tại: {VECTORIZER_PATH}")


def main():
    print("=" * 60)
    print("BASELINE SENTIMENT MODEL TRAINING")
    print("=" * 60)

    # Bước 1: Đọc dữ liệu
    print("\n[1] Đọc dữ liệu sạch...")
    df = load_dataset()
    print(f"Số dòng dữ liệu: {len(df)}")

    # Bước 2: Chọn X và y
    print("\n[2] Chọn input X và label y...")
    X = df["clean_review"].astype(str)
    y = df["label"].astype(str)
    print("Phân bố label:")
    print(y.value_counts())

    # Bước 3: Chia train/test
    print("\n[3] Chia train/test (80/20, random_state=42)...")
    stratify = y if should_stratify(y) else None
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=stratify,
    )
    print(f"Train size: {len(X_train)}")
    print(f"Test size: {len(X_test)}")

    # Bước 4: Vector hóa TF-IDF
    print("\n[4] Vector hóa text bằng TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    print(f"TF-IDF train shape: {X_train_tfidf.shape}")
    print(f"TF-IDF test shape: {X_test_tfidf.shape}")

    # Bước 5: Train nhiều model
    print("\n[5] Huấn luyện các model baseline...")
    results = train_all_models(X_train_tfidf, X_test_tfidf, y_train, y_test)

    # Bước 6: Chọn model tốt nhất
    print("\n" + "=" * 60)
    print("CHỌN MODEL TỐT NHẤT")
    print("=" * 60)
    best = select_best_model(results)
    print(f"Model tốt nhất: {best['model']}")
    print(f"Accuracy: {best['accuracy']:.4f}")
    print(f"Macro F1: {best['macro_f1']:.4f}")
    print(f"Weighted F1: {best['weighted_f1']:.4f}")

    # Bước 7: Lưu artifacts
    print("\n[7] Lưu model và vectorizer tốt nhất...")
    save_best_model(best["fitted_model"], vectorizer)

    # Bước 8: Lưu bảng so sánh
    print("\n[8] Lưu bảng so sánh model...")
    save_comparison_csv(results, MODEL_COMPARISON_PATH)

    print("\n" + "=" * 60)
    print("HOÀN TẤT TRAIN BASELINE MODEL")
    print("=" * 60)

    return best, vectorizer, results


if __name__ == "__main__":
    main()
