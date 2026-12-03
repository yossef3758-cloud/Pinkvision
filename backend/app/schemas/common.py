"""Shared Pydantic schemas across endpoints."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ImageMeta(BaseModel):
    """Metadata describing an active cached image."""

    image_id: str
    filename: str
    width: int
    height: int
    channels: int
    shape: List[int]
    is_sample: bool = False


class UploadImageResponse(ImageMeta):
    """Response returned after image upload or sample selection."""

    preview_base64: str


class SampleInfo(BaseModel):
    """Built-in sample preset metadata."""

    id: str
    name: str
    category: str
    description: str
    width: int
    height: int
    channels: int
    shape: List[int]
    preview_base64: str


class CropRect(BaseModel):
    """Explicit pixel crop coordinates matching X1, Y1, X2, Y2."""

    x1: int = Field(default=50, ge=0)
    y1: int = Field(default=50, ge=0)
    x2: int = Field(default=300, ge=1)
    y2: int = Field(default=300, ge=1)


class ErrorResponse(BaseModel):
    """Structured API error envelope."""

    error: str
    detail: Optional[Any] = None
    extra: Optional[Dict[str, Any]] = None
