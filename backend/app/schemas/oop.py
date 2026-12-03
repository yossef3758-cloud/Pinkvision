"""Schemas for Lab 1: Python & OOP."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field


class PixelInspectRequest(BaseModel):
    image_id: str
    x: int = Field(ge=0)
    y: int = Field(ge=0)


class PixelInspectResponse(BaseModel):
    shape: List[int]
    dtype: str
    coords: List[int]
    rgb: List[int]
    bgr: List[int]
    hex_color: str
    python_code: str


class PipelineStepSpec(BaseModel):
    type: Literal["grayscale", "invert", "threshold", "rotate", "quantize"]
    params: Dict[str, Any] = Field(default_factory=dict)


class PipelineRequest(BaseModel):
    image_id: str
    steps: List[PipelineStepSpec] = Field(default_factory=list, max_length=12)


class PipelineTraceItem(BaseModel):
    step: int
    class_name: str
    call_repr: str
    shape: List[int]
    dtype: str


class PipelineResponse(BaseModel):
    original_image: str
    processed_image: str
    trace: List[PipelineTraceItem]
    python_code: str
