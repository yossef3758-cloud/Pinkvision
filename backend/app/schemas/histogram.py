"""Schemas for Lab 4: Histogram & ROI Masking."""

from typing import Any, Dict, Literal
from pydantic import BaseModel, Field
from .common import CropRect


class HistogramRequest(BaseModel):
    image_id: str
    mode: Literal["both", "grayscale", "rgb"] = "both"
    bins: Literal[16, 32, 64, 256] = 256
    mask_preset: Literal["full", "center", "top_half", "custom"] = "full"
    custom_rect: CropRect = Field(default_factory=lambda: CropRect(x1=60, y1=40, x2=300, y2=240))


class HistogramResponse(BaseModel):
    original_image: str
    overlay_image: str
    hist_data: Dict[str, Any]
    metrics: Dict[str, Any]
    resolved_rect: Dict[str, int]
    python_code: str
