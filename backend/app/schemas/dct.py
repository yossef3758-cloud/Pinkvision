"""Schemas for Lab 7: 8x8 DCT & IDCT."""

from typing import Any, Dict, List
from pydantic import BaseModel, Field


class DctRequest(BaseModel):
    image_id: str
    threshold: float = Field(default=10.0, ge=0.0, le=150.0)
    block_row: int = Field(default=4, ge=0)
    block_col: int = Field(default=4, ge=0)


class DctBlockData(BaseModel):
    row: int
    col: int
    max_rows: int
    max_cols: int
    pixel_bounds: Dict[str, int]
    dct_8x8: List[List[float]]
    pixels_8x8: List[List[int]]


class DctResponse(BaseModel):
    original_aligned: str
    spectrum_image: str
    reconstructed_image: str
    block_data: DctBlockData
    metrics: Dict[str, Any]
    python_code: str
