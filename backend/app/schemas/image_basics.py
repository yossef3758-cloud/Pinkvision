"""Schemas for Lab 3: Digital Image Processing."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field
from .common import CropRect


class ImageBasicsRequest(BaseModel):
    image_id: str
    mode: Literal["grayscale", "threshold", "crop", "resize", "rotate", "bgr_trap"] = "grayscale"
    threshold: int = Field(default=127, ge=0, le=255)
    scale_pct: int = Field(default=50, ge=10, le=200)
    angle: Literal[0, 90, 180, 270] = 90
    crop: CropRect = Field(default_factory=CropRect)


class ImageBasicsResponse(BaseModel):
    mode: str
    original_image: str
    processed_image: str
    input_shape: List[int]
    output_shape: List[int]
    metrics: Dict[str, Any]
    python_code: str
