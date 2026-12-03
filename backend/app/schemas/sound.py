"""Schemas for Lab 2: Digital Sound."""

from typing import Dict, List
from pydantic import BaseModel, Field


class SoundSimRequest(BaseModel):
    freq: float = Field(default=5.0, ge=1.0, le=30.0)
    fs: float = Field(default=25.0, ge=4.0, le=80.0)
    gain: float = Field(default=1.0, ge=0.2, le=2.2)
    bits: int = Field(default=3, ge=1, le=8)


class SoundSeries(BaseModel):
    t_analog: List[float]
    y_analog: List[float]
    t_sampled: List[float]
    y_sampled: List[float]
    y_quantized: List[float]
    t_dac: List[float]
    y_dac: List[float]
    quant_levels: List[float]


class SoundSimResponse(BaseModel):
    freq: float
    fs: float
    gain: float
    bits: int
    levels: int
    nyquist_min: float
    is_aliasing: bool
    apparent_freq: float
    clipping_detected: bool
    mse: float
    sqnr_db: float | None
    series: SoundSeries
    python_code: str
