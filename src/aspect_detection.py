"""
Aspect Detection - Nhận diện khía cạnh (aspect) trong review tiếng Việt.
Dùng phương pháp keyword rule-based để phát hiện các aspect trong review.
Mỗi review có thể chứa nhiều aspect.
Nếu không phát hiện được aspect nào thì trả về "khac".
"""
import csv
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASPECT_KEYWORDS_PATH = PROJECT_ROOT / "data" / "external" / "aspect_keywords.csv"
DATA_INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_reviews.csv"
DATA_OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "final_reviews.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"


def load_aspect_keywords(path=ASPECT_KEYWORDS_PATH):
    """Đọc file aspect_keywords.csv, trả về dict: aspect -> list keywords."""
    keyword_path = Path(path)
    if not keyword_path.exists():
        raise FileNotFoundError(f"Khong tim thay file aspect keywords: {keyword_path}")

    aspects = {}
    with keyword_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            aspect = row.get("aspect", "").strip()
            keywords_raw = row.get("keywords", "").strip()
            if not aspect or not keywords_raw:
                continue
            keywords = [kw.strip().lower() for kw in keywords_raw.split(";") if kw.strip()]
            if aspect in aspects:
                aspects[aspect].extend(keywords)
            else:
                aspects[aspect] = keywords

    for aspect in aspects:
        aspects[aspect] = list(set(aspects[aspect]))

    return aspects


def detect_aspects(text, aspects_dict):
    """
    Phát hiện các aspect có trong một review.

    Args:
        text: văn bản review đã được làm sạch.
        aspects_dict: dict với key=aspect_name, value=list keywords.

    Returns:
        List các aspect được phát hiện. Nếu không có aspect nào, trả về ["khac"].
    """
    if not text or not isinstance(text, str):
        return ["khac"]

    text_lower = text.lower()
    found_aspects = []

    for aspect, keywords in aspects_dict.items():
        for keyword in keywords:
            if keyword in text_lower:
                if aspect not in found_aspects:
                    found_aspects.append(aspect)
                break

    if not found_aspects:
        return ["khac"]

    return found_aspects


def analyze_aspects(df, aspects_dict):
    """Phân tích aspect: số lượng, phân bố, aspect trong review negative."""
    all_aspects = []
    for aspects in df["aspect"]:
        if isinstance(aspects, str):
            parsed = [a.strip() for a in aspects.replace("[", "").replace("]", "").replace("'", "").split(",") if a.strip()]
            all_aspects.extend(parsed)
        elif isinstance(aspects, list):
            all_aspects.extend(aspects)

    aspect_counts = pd.Series(all_aspects).value_counts()

    negative_reviews = df[df["label"] == "negative"]
    negative_aspects = []
    for aspects in negative_reviews["aspect"]:
        if isinstance(aspects, str):
            parsed = [a.strip() for a in aspects.replace("[", "").replace("]", "").replace("'", "").split(",") if a.strip()]
            negative_aspects.extend(parsed)
        elif isinstance(aspects, list):
            negative_aspects.extend(aspects)

    negative_aspect_counts = pd.Series(negative_aspects).value_counts()

    return aspect_counts, negative_aspect_counts


def plot_aspect_distribution(aspect_counts, output_path):
    """Vẽ biểu đồ phân bố aspect."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    colors = plt.cm.Blues([(i + 3) / (len(aspect_counts) + 3) for i in range(len(aspect_counts))])
    bars = ax.barh(aspect_counts.index[::-1], aspect_counts.values[::-1], color=colors[::-1])
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.5, bar.get_y() + bar.get_height() / 2, f"{int(width)}", va="center", fontsize=10)
    ax.set_xlabel("So luong review", fontsize=12)
    ax.set_ylabel("Aspect", fontsize=12)
    ax.set_title("Phan bo Aspect trong Reviews", fontsize=14, fontweight="bold")
    ax.set_xlim(0, aspect_counts.values.max() * 1.15)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Da luu bieu do aspect tai: {output_path}")


def main():
    print("=" * 60)
    print("ASPECT DETECTION")
    print("=" * 60)

    print("\n[1] Doc aspect keywords...")
    aspects_dict = load_aspect_keywords()
    print(f"So luong aspect: {len(aspects_dict)}")
    for aspect, keywords in aspects_dict.items():
        print(f"  - {aspect}: {len(keywords)} keywords")

    print("\n[2] Doc du lieu cleaned reviews...")
    df = pd.read_csv(DATA_INPUT_PATH)
    df = df.dropna(subset=["clean_review"]).copy()
    df = df[df["clean_review"].astype(str).str.strip().ne("")]
    print(f"So dong du lieu: {len(df)}")

    print("\n[3] Phat hien aspect cho tung review...")
    df["aspect"] = df["clean_review"].apply(lambda x: detect_aspects(x, aspects_dict))

    print("\n[4] Chuyen aspect thanh chuoi de luu CSV...")
    df["aspect_str"] = df["aspect"].apply(lambda x: "; ".join(x))

    print("\n[5] Phan tich aspect...")
    aspect_counts, negative_aspect_counts = analyze_aspects(df, aspects_dict)

    print("\nTong so aspect phat hien theo loai:")
    print(aspect_counts)

    print("\nAspect xuat hien nhieu nhat trong review negative:")
    print(negative_aspect_counts.head(5))

    print("\n[6] Ve bieu do phan bo aspect...")
    fig_path = FIGURES_DIR / "aspect_distribution.png"
    plot_aspect_distribution(aspect_counts, fig_path)

    print("\n[7] Luu final_reviews.csv...")
    cols_to_save = [c for c in df.columns if c != "aspect_str"]
    if "aspect_str" in df.columns:
        df["aspect"] = df["aspect_str"]
        df = df.drop(columns=["aspect_str"])
    else:
        df["aspect"] = df["aspect"].apply(lambda x: "; ".join(x) if isinstance(x, list) else x)

    for col in ["id", "review", "rating", "label", "clean_review", "aspect"]:
        if col in df.columns:
            cols_to_save = [col if c == col else c for c in cols_to_save]

    cols_order = ["id", "review", "rating", "label", "clean_review", "aspect"]
    existing_cols = [c for c in cols_order if c in df.columns]
    df_output = df[existing_cols].copy()

    DATA_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_output.to_csv(DATA_OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"Da luu tai: {DATA_OUTPUT_PATH}")

    print("\n" + "=" * 60)
    print("HOAN TAT ASPECT DETECTION")
    print("=" * 60)

    return df_output


if __name__ == "__main__":
    main()
