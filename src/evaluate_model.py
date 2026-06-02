"""
Danh gia model sentiment da duoc train.
Load model va vectorizer, danh gia tren tap test,
ve confusion matrix, phan tich loi du doan.
"""
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_reviews.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "sentiment_model.pkl"
VECTORIZER_PATH = PROJECT_ROOT / "models" / "tfidf_vectorizer.pkl"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
ERROR_PATH = REPORTS_DIR / "error_analysis.csv"


def should_stratify(y):
    """Dùng stratify khi mỗi label có ít nhất 2 mẫu."""
    return y.value_counts().min() >= 2


def load_data_and_model():
    """Load du lieu, model va vectorizer."""
    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["clean_review", "label"]).copy()
    df = df[df["clean_review"].astype(str).str.strip().ne("")]
    df = df[df["label"].astype(str).str.strip().ne("")]

    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

    return df, model, vectorizer


def predict_and_evaluate(df, model, vectorizer):
    """Chia du lieu, du doan tren tap test, tra ve ket qua."""
    X = df["clean_review"].astype(str)
    y = df["label"].astype(str)

    stratify = y if should_stratify(y) else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )

    X_test_tfidf = vectorizer.transform(X_test)
    y_pred = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    cm = confusion_matrix(y_test, y_pred, labels=model.classes_)

    return X_test, y_test, y_pred, accuracy, report, cm


def plot_confusion_matrix(cm, labels, output_path):
    """Ve va luu confusion matrix."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=labels,
        yticklabels=labels,
        linewidths=0.5,
        linecolor="gray",
    )
    plt.xlabel("Nhan du doan", fontsize=12)
    plt.ylabel("Nhan that", fontsize=12)
    plt.title("Confusion Matrix - Sentiment Model", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Da luu confusion matrix tai: {output_path}")


def save_error_analysis(X_test, y_test, y_pred, output_path):
    """Luu bang phan tich loi du doan sai."""
    errors = X_test[y_test != y_pred].copy()
    error_df = pd.DataFrame({
        "review": errors.values,
        "true_label": y_test[y_test != y_pred].values,
        "predicted_label": y_pred[y_test != y_pred],
    })
    error_df = error_df.reset_index(drop=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    error_df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Da luu phan tich loi tai: {output_path}")
    return error_df


def main():
    print("=" * 60)
    print("MODEL EVALUATION")
    print("=" * 60)

    print("\n[1] Load du lieu, model va vectorizer...")
    df, model, vectorizer = load_data_and_model()
    print(f"So dong du lieu: {len(df)}")

    print("\n[2] Du doan va danh gia tren tap test...")
    X_test, y_test, y_pred, accuracy, report, cm = predict_and_evaluate(
        df, model, vectorizer
    )

    print("\n" + "=" * 40)
    print("KET QUA DANH GIA")
    print("=" * 40)
    print(f"\nAccuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    print("\nConfusion Matrix:")
    print(pd.DataFrame(cm, index=model.classes_, columns=model.classes_))

    print("\n[3] Ve confusion matrix...")
    cm_path = FIGURES_DIR / "confusion_matrix.png"
    plot_confusion_matrix(cm, model.classes_, cm_path)

    print("\n[4] Luu phan tich loi du doan...")
    error_df = save_error_analysis(X_test, y_test, y_pred, ERROR_PATH)
    print(f"Tong so loi: {len(error_df)}")
    print(f"Ti le loi: {len(error_df) / len(X_test) * 100:.2f}%")

    if len(error_df) > 0:
        print("\nMau loi du doan (5 dong dau):")
        print(error_df.head())

    print("\n" + "=" * 60)
    print("HOAN TAT DANH GIA MODEL")
    print("=" * 60)


if __name__ == "__main__":
    main()
