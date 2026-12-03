"""Schemas for Lab 8: Wavelet Transform (Haar & db5)."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field


class WaveletRequest(BaseModel):
    image_id: str
    wavelet: Literal["db5", "haar"] = "db5"
    level: int = Field(default=1, ge=1, le=3)
    threshold: float = Field(default=0.0, ge=0.0, le=80.0)
    view_mode: Literal["grid", "pyramid"] = "grid"


class WaveletResponse(BaseModel):
    original_image: str
    subbands_image: str
    reconstructed_image: str
    metrics: Dict[str, Any]
    python_code: str


class Haar2x2Request(BaseModel):
    matrix: List[List[float]] = Field(min_length=2, max_length=2)


class Haar2x2Response(BaseModel):
    input: List[List[float]]
    cA: float
    cH: float
    cV: float
    cD: float
