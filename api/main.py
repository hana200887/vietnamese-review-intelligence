"""
FastAPI - API du doan sentiment va aspect cho review Shopee/e-commerce.
Dung uvicorn de chay server.
"""
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from predict import predict_review
from api.schemas import (
    ErrorResponse,
    HealthResponse,
    PredictionOutput,
    ReviewInput,
)

app = FastAPI(
    title="Vietnamese Review Intelligence API",
    description=(
        "API du doan sentiment (positive/negative) va aspect detection "
        "cho review thuong mai dien tu Shopee/e-commerce tieng Viet. "
        "Su dung TF-IDF + Linear SVM."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=HealthResponse, tags=["Root"])
def root():
    """Tra ve thong tin project va trang thai API."""
    return {
        "name": "Vietnamese Review Intelligence API",
        "version": "1.0.0",
        "description": (
            "API du doan sentiment va aspect cho review Shopee/e-commerce tieng Viet. "
            "Su dung TF-IDF + Linear SVM. Duoc xay dung boi Vietnamese Review "
            "Intelligence Platform."
        ),
        "status": "running",
    }


@app.post(
    "/predict",
    response_model=PredictionOutput,
    responses={400: {"model": ErrorResponse}},
    tags=["Prediction"],
)
def predict(review_input: ReviewInput):
    """
    Du doan sentiment va aspect cho mot review.

    - **review**: Van ban review tieng Viet can phan tich (bat buoc).

    Tra ve:
    - **original_review**: Review goc.
    - **clean_review**: Review da lam sach.
    - **sentiment**: Nhan sentiment (positive/negative).
    - **confidence**: Do tin cay cua du doan (0.0 - 1.0).
    - **aspects**: Danh sach aspect phat hien duoc.
    """
    review_text = review_input.review

    if not review_text or not review_text.strip():
        return {
            "original_review": "",
            "clean_review": "",
            "sentiment": "",
            "confidence": None,
            "aspects": [],
        }

    result = predict_review(review_text)

    if result.get("error"):
        return {
            "original_review": result["original_review"],
            "clean_review": result.get("clean_review", ""),
            "sentiment": result.get("sentiment", ""),
            "confidence": result.get("confidence"),
            "aspects": result.get("aspects", []),
        }

    return {
        "original_review": result["original_review"],
        "clean_review": result["clean_review"],
        "sentiment": result["sentiment"],
        "confidence": result["confidence"],
        "aspects": result["aspects"],
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Kiem tra trang thai hoat dong cua API."""
    return {"status": "healthy", "service": "Vietnamese Review Intelligence API"}
