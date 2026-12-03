"""Schemas for Lab 5: Color Models (CMY, CMYK, HSV)."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field


class ColorModelRequest(BaseModel):
    image_id: str
    mode: Literal["cmyk", "cmy", "reconstruct_cmyk", "hsv"] = "cmyk"
    plate_style: Literal["tinted", "ink_density"] = "tinted"


class ColorPlateItem(BaseModel):
    label: str
    image: str


class ColorModelResponse(BaseModel):
    mode: str
    original_image: str
    main_image: str
    plates: List[ColorPlateItem]
    metrics: Dict[str, Any]
    python_code: str


class PixelCalcRequest(BaseModel):
    r: int = Field(ge=0, le=255)
    g: int = Field(ge=0, le=255)
    b: int = Field(ge=0, le=255)


class PixelCalcResponse(BaseModel):
    rgb: List[int]
    hex_color: str
    cmy: Dict[str, float]
    cmyk: Dict[str, float]
    hsv: Dict[str, float]
