"""Schemas for Lab 6: Image Quantization."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field


class QuantizeRequest(BaseModel):
    image_id: str
    bits: int = Field(default=3, ge=1, le=8)
    view_mode: Literal["comparison", "all_depths"] = "comparison"


class QuantizeDepthItem(BaseModel):
    bits: int
    levels: int
    mse: float
    psnr_db: float | None
    image: str


class QuantizeResponse(BaseModel):
    original_image: str
    processed_image: str
    depth_grid: List[QuantizeDepthItem]
    metrics: Dict[str, Any]
    python_code: str


class Array1DRequest(BaseModel):
    values: List[float] = Field(min_length=1, max_length=32)


class Array1DResponse(BaseModel):
    input: List[float]
    bit_3: List[float]
    bit_2: List[float]
    bit_1: List[float]
