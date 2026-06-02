"""
Streamlit Dashboard - Vietnamese E-commerce Review Intelligence Dashboard.
Hien thi phan tich du lieu, biểu do va cho phep du doan review moi.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

FINAL_REVIEWS_PATH = PROJECT_ROOT / "data" / "processed" / "final_reviews.csv"
CLEANED_REVIEWS_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_reviews.csv"

st.set_page_config(
    page_title="Vietnamese Review Intelligence Dashboard",
    page_icon="",
    layout="wide",
)

st.title("Vietnamese E-commerce Review Intelligence Dashboard")
st.markdown("**Vietnamese Review Intelligence Platform** - Phan tich va du doan review Shopee/e-commerce")

# ---- Load data ----
@st.cache_data
def load_data():
    """Doc du lieu tu final_reviews.csv, neu chua co thi dung cleaned_reviews.csv."""
    if FINAL_REVIEWS_PATH.exists():
        df = pd.read_csv(FINAL_REVIEWS_PATH, encoding="utf-8-sig")
    else:
        df = pd.read_csv(CLEANED_REVIEWS_PATH, encoding="utf-8-sig")
        df["aspect"] = "khac"
    df = df.dropna(subset=["clean_review", "label"]).copy()
    df = df[df["clean_review"].astype(str).str.strip().ne("")]
    return df


df = load_data()
total_reviews = len(df)

# ---- KPI Cards ----
st.markdown("### Tong quan")
col1, col2, col3, col4 = st.columns(4)

avg_rating = df["rating"].mean() if "rating" in df.columns else None
label_counts = df["label"].value_counts()
positive_count = label_counts.get("positive", 0)
negative_count = label_counts.get("negative", 0)

# Parse aspects
all_aspects = []
for asp in df["aspect"].dropna():
    if isinstance(asp, str):
        parts = [a.strip() for a in asp.replace(";", ",").split(",") if a.strip()]
        all_aspects.extend(parts)
aspect_set = set(all_aspects)

col1.metric("Tong so Review", f"{total_reviews:,}")
if avg_rating is not None and not pd.isna(avg_rating):
    col2.metric("Rating trung binh", f"{avg_rating:.2f}")
col3.metric("Positive", f"{positive_count:,}")
col4.metric("So Aspect", f"{len(aspect_set)}")

st.divider()

# ---- Filters ----
st.markdown("### Loc du lieu")
filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    label_filter = st.selectbox(
        "Loc theo Sentiment",
        options=["Tat ca"] + sorted(df["label"].unique().tolist()),
    )

with filter_col2:
    if "rating" in df.columns:
        rating_options = ["Tat ca"] + sorted(df["rating"].dropna().unique().astype(int).tolist())
        rating_filter = st.selectbox("Loc theo Rating", options=rating_options)
    else:
        rating_filter = "Tat ca"

with filter_col3:
    aspect_options = ["Tat ca"] + sorted(aspect_set)
    aspect_filter = st.selectbox("Loc theo Aspect", options=aspect_options)

# Apply filters
df_filtered = df.copy()
if label_filter != "Tat ca":
    df_filtered = df_filtered[df_filtered["label"] == label_filter]
if rating_filter != "Tat ca" and "rating" in df.columns:
    df_filtered = df_filtered[df_filtered["rating"] == rating_filter]
if aspect_filter != "Tat ca":
    df_filtered = df_filtered[df_filtered["aspect"].str.contains(aspect_filter, na=False)]

st.caption(f"Hien thi {len(df_filtered):,} / {total_reviews:,} review")

# ---- Charts ----
st.markdown("### Bieu do phan tich")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("**Phan bo Sentiment**")
    fig_label = px.pie(
        df_filtered["label"].value_counts().reset_index(),
        names="label",
        values="count",
        title="Phan bo Label",
        color="label",
        color_discrete_map={"positive": "#2ecc71", "negative": "#e74c3c"},
    )
    st.plotly_chart(fig_label, use_container_width=True)

with chart_col2:
    if "rating" in df_filtered.columns:
        st.markdown("**Phan bo Rating**")
        fig_rating = px.bar(
            df_filtered["rating"].value_counts().sort_index().reset_index(),
            x="rating",
            y="count",
            title="Phan bo Rating",
            labels={"rating": "Rating (1-5)", "count": "So luong"},
            color="count",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig_rating, use_container_width=True)
    else:
        st.markdown("**Phan bo Aspect**")
        asp_series = df_filtered["aspect"].dropna()
        all_asp = []
        for asp in asp_series:
            if isinstance(asp, str):
                parts = [a.strip() for a in asp.replace(";", ",").split(",") if a.strip()]
                all_asp.extend(parts)
        asp_counts = pd.Series(all_asp).value_counts
        fig_asp = px.bar(
            x=asp_counts().values[::-1],
            y=asp_counts().index[::-1],
            orientation="h",
            title="Phan bo Aspect",
            labels={"x": "So luong", "y": "Aspect"},
            color=asp_counts().values[::-1],
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig_asp, use_container_width=True)

chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    st.markdown("**Top 15 Words**")
    from collections import Counter
    words = " ".join(df_filtered["clean_review"].astype(str)).split()
    top_words = Counter(words).most_common(15)
    if top_words:
        tw_df = pd.DataFrame(top_words, columns=["word", "count"])
        fig_words = px.bar(
            tw_df,
            x="count",
            y="word",
            orientation="h",
            title="Top 15 Words",
            labels={"count": "So lan xuat hien", "word": "Tu"},
            color="count",
            color_continuous_scale="Greens",
        )
        st.plotly_chart(fig_words, use_container_width=True)

with chart_col4:
    st.markdown("**Phan bo Aspect**")
    asp_series2 = df_filtered["aspect"].dropna()
    all_asp2 = []
    for asp in asp_series2:
        if isinstance(asp, str):
            parts = [a.strip() for a in asp.replace(";", ",").split(",") if a.strip()]
            all_asp2.extend(parts)
    asp_counts2 = pd.Series(all_asp2).value_counts()
    fig_asp2 = px.bar(
        x=asp_counts2.values[::-1],
        y=asp_counts2.index[::-1],
        orientation="h",
        title="Phan bo Aspect",
        labels={"x": "So luong", "y": "Aspect"},
        color=asp_counts2.values[::-1],
        color_continuous_scale="Oranges",
    )
    st.plotly_chart(fig_asp2, use_container_width=True)

st.divider()

# ---- Review Prediction ----
st.markdown("### Du doan Review moi")
st.markdown("Nhap mot review de du doan sentiment va aspect:")

col_input1, col_input2 = st.columns([4, 1])
with col_input1:
    review_input = st.text_input(
        "Review",
        placeholder="VD: San pham dep, giao hang nhanh, shop rat nhiệt tinh!",
        label_visibility="collapsed",
    )
with col_input2:
    predict_btn = st.button("Du doan", use_container_width=True)

if review_input and predict_btn:
    from predict import predict_review

    with st.spinner("Dang du doan..."):
        result = predict_review(review_input)

    col_res1, col_res2, col_res3 = st.columns(3)

    sentiment = result.get("sentiment", "N/A")
    sentiment_color = "green" if sentiment == "positive" else "red"
    sentiment_icon = "" if sentiment == "positive" else ""

    with col_res1:
        st.markdown("**Sentiment**")
        st.markdown(
            f"<h2 style='color:{sentiment_color}'>{sentiment_icon}{sentiment.upper()}</h2>",
            unsafe_allow_html=True,
        )

    with col_res2:
        conf = result.get("confidence")
        st.markdown("**Confidence**")
        if conf is not None:
            st.markdown(f"<h3>{conf*100:.1f}%</h3>", unsafe_allow_html=True)
        else:
            st.markdown("N/A")

    with col_res3:
        aspects = result.get("aspects", [])
        st.markdown("**Aspects**")
        if aspects:
            for asp in aspects:
                st.markdown(f"- `{asp}`")
        else:
            st.markdown("Khong co aspect")

    with st.expander("Xem chi tiet"):
        st.markdown(f"**Review goc:** {result.get('original_review', '')}")
        st.markdown(f"**Review sach:** {result.get('clean_review', '')}")

st.divider()

# ---- Sample Reviews ----
with st.expander("Xem mau review"):
    st.dataframe(
        df_filtered[["review", "clean_review", "label", "aspect"]].head(20),
        use_container_width=True,
    )

# ---- Footer ----
st.markdown("---")
st.caption(
    "Xay dung boi **Vietnamese Review Intelligence Platform** | "
    "Model: TF-IDF + Linear SVM | "
    f"Data: {total_reviews:,} reviews"
)
