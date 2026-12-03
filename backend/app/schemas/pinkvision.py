"""Schemas for the dedicated PinkVision 11-Operation Classic Studio."""

from typing import Any, Dict, List, Literal
from pydantic import BaseModel, Field
from .common import CropRect


PINKVISION_OPERATIONS = (
    "RGB to CMY",
    "RGB to CMYK",
    "RGB to HSV",
    "DWT Decomposition",
    "DWT Reconstruction",
    "Multi-Level DWT",
    "Multi-Level Reconstruction",
    "Image Cropping",
    "Image Resizing",
    "Image Rescaling",
    "Image Quantization",
)

PinkVisionOperationName = Literal[
    "RGB to CMY",
    "RGB to CMYK",
    "RGB to HSV",
    "DWT Decomposition",
    "DWT Reconstruction",
    "Multi-Level DWT",
    "Multi-Level Reconstruction",
    "Image Cropping",
    "Image Resizing",
    "Image Rescaling",
    "Image Quantization",
]


class PinkVisionProcessRequest(BaseModel):
    """Parameters matching the original PinkVision Colab notebook controls."""

    image_id: str
    operation: PinkVisionOperationName
    crop: CropRect = Field(default_factory=CropRect)
    scale: Literal[0.25, 0.5, 0.75] = 0.5
    levels: Literal[32, 16, 8, 4] = 32


class PinkVisionProcessResponse(BaseModel):
    """Result payload for a PinkVision classic operation."""

    operation: str
    original_image: str
    processed_image: str
    metadata: Dict[str, Any]
    python_code: str


class PinkVisionOperationInfo(BaseModel):
    """Descriptor for one of the 11 PinkVision classic operations."""

    name: str
    category: str
    description: str
    controls: List[str]
