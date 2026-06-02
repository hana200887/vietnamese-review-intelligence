"""
FastAPI schemas - Dinh nghia request/response cho API.
"""
from typing import List, Optional

from pydantic import BaseModel, Field


class ReviewInput(BaseModel):
    """Schema cho input cua endpoint /predict."""

    review: str = Field(
        ...,
        description="Van ban review can du doan sentiment",
        min_length=1,
        examples=["San pham dep, giao hang nhanh!"],
    )


class PredictionOutput(BaseModel):
    """Schema cho output cua endpoint /predict."""

    original_review: str = Field(..., description="Review goc (chua xu ly)")
    clean_review: str = Field(..., description="Review da duoc lam sach")
    sentiment: str = Field(..., description="Nhan sentiment: positive hoac negative")
    confidence: Optional[float] = Field(
        None,
        description="Do tin cay cua du doan (0.0 - 1.0)",
        ge=0.0,
        le=1.0,
    )
    aspects: List[str] = Field(
        ...,
        description="Danh sach cac aspect phat hien duoc trong review",
    )


class ErrorResponse(BaseModel):
    """Schema cho response loi."""

    error: str = Field(..., description="Thong bao loi")
    detail: Optional[str] = Field(None, description="Chi tiet loi (neu co)")


class HealthResponse(BaseModel):
    """Schema cho endpoint /."""

    name: str = Field(default="Vietnamese Review Intelligence API")
    version: str = Field(default="1.0.0")
    description: str = Field(
        default="API du doan sentiment va aspect cho review Shopee/e-commerce tieng Viet"
    )
    status: str = Field(default="running")
