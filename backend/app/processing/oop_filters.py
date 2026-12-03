"""Lab 1: Real Python OOP image filter hierarchy & NumPy pixel inspector."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Tuple
import cv2
import numpy as np


class ImageFilter(ABC):
    """Abstract base class demonstrating polymorphism across image filters."""

    @property
    @abstractmethod
    def call_repr(self) -> str:
        """Human-readable constructor call representation."""

    @abstractmethod
    def apply(self, img: np.ndarray) -> np.ndarray:
        """Apply filter to an image array and return transformed array."""


class GrayscaleFilter(ImageFilter):
    @property
    def call_repr(self) -> str:
        return "GrayscaleFilter()"

    def apply(self, img: np.ndarray) -> np.ndarray:
        if img.ndim == 2:
            return img.copy()
        return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)


class InvertFilter(ImageFilter):
    @property
    def call_repr(self) -> str:
        return "InvertFilter()"

    def apply(self, img: np.ndarray) -> np.ndarray:
        return (255 - img).astype(np.uint8)


class ThresholdFilter(ImageFilter):
    def __init__(self, threshold: int = 127) -> None:
        self.threshold = int(threshold)

    @property
    def call_repr(self) -> str:
        return f"ThresholdFilter(t={self.threshold})"

    def apply(self, img: np.ndarray) -> np.ndarray:
        gray = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        _, binary = cv2.threshold(gray, self.threshold, 255, cv2.THRESH_BINARY)
        return binary


class RotateFilter(ImageFilter):
    def __init__(self, angle: int = 90) -> None:
        self.angle = int(angle)

    @property
    def call_repr(self) -> str:
        return f"RotateFilter(angle={self.angle})"

    def apply(self, img: np.ndarray) -> np.ndarray:
        if self.angle == 90:
            return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
        if self.angle == 180:
            return cv2.rotate(img, cv2.ROTATE_180)
        if self.angle == 270:
            return cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
        return img.copy()


class QuantizeFilter(ImageFilter):
    def __init__(self, bits: int = 4) -> None:
        self.bits = max(1, min(8, int(bits)))

    @property
    def call_repr(self) -> str:
        return f"QuantizeFilter(bits={self.bits})"

    def apply(self, img: np.ndarray) -> np.ndarray:
        levels = 2 ** self.bits
        step = 256.0 / levels
        return (np.floor(img.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)


def build_filter(step_type: str, params: Dict[str, Any]) -> ImageFilter:
    """Instantiate concrete ImageFilter subclass from request specification."""
    if step_type == "grayscale":
        return GrayscaleFilter()
    if step_type == "invert":
        return InvertFilter()
    if step_type == "threshold":
        return ThresholdFilter(threshold=int(params.get("threshold", 127)))
    if step_type == "rotate":
        return RotateFilter(angle=int(params.get("angle", 90)))
    if step_type == "quantize":
        return QuantizeFilter(bits=int(params.get("bits", 4)))
    raise ValueError(f"Unknown filter type: {step_type}")


def inspect_pixel(rgb: np.ndarray, x: int, y: int) -> Dict[str, Any]:
    """Return exact NumPy shape, dtype, RGB, BGR, and hex color at [y, x]."""
    h, w, c = rgb.shape
    cx = max(0, min(w - 1, int(x)))
    cy = max(0, min(h - 1, int(y)))
    r, g, b = [int(v) for v in rgb[cy, cx]]
    return {
        "shape": [int(h), int(w), int(c)],
        "dtype": str(rgb.dtype),
        "coords": [cy, cx],
        "rgb": [r, g, b],
        "bgr": [b, g, r],
        "hex_color": f"#{r:02X}{g:02X}{b:02X}",
    }


def run_oop_pipeline(
    rgb: np.ndarray, steps: List[Dict[str, Any]]
) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """Execute sequential OOP filter pipeline and trace exact intermediate shapes."""
    current = rgb.copy()
    trace: List[Dict[str, Any]] = []
    for idx, step in enumerate(steps, start=1):
        flt = build_filter(step["type"], step.get("params", {}))
        current = flt.apply(current)
        trace.append(
            {
                "step": idx,
                "class_name": type(flt).__name__,
                "call_repr": flt.call_repr,
                "shape": [int(s) for s in current.shape],
                "dtype": str(current.dtype),
            }
        )
    return current, trace
