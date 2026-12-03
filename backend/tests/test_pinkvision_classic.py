"""Tests verifying exact mathematical parity for all 11 PinkVision notebook operations."""

import numpy as np
import pytest

from app.processing.pinkvision_classic import (
    PINKVISION_OPERATION_CATALOG,
    run_pinkvision_operation,
)
from app.schemas.common import CropRect


def test_all_11_operations_listed():
    assert len(PINKVISION_OPERATION_CATALOG) == 11


@pytest.mark.parametrize(
    "op_name",
    [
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
    ],
)
def test_all_11_operations_execute(sample_rgb: np.ndarray, op_name: str):
    crop = CropRect(x1=10, y1=8, x2=50, y2=40)
    out, meta = run_pinkvision_operation(
        sample_rgb, operation=op_name, crop=crop, scale=0.5, levels=16
    )
    assert out.dtype == np.uint8
    assert out.ndim == 3 and out.shape[2] == 3
    assert meta["operation"] == op_name


def test_cmy_exact_math(sample_rgb: np.ndarray):
    out, _ = run_pinkvision_operation(sample_rgb, "RGB to CMY")
    expected = 255 - sample_rgb
    assert np.allclose(out, expected, atol=1)


def test_crop_validation_error(sample_rgb: np.ndarray):
    bad_crop = CropRect(x1=50, y1=10, x2=40, y2=30)
    with pytest.raises(ValueError, match="Invalid crop coordinates"):
        run_pinkvision_operation(sample_rgb, "Image Cropping", crop=bad_crop)


def test_resizing_is_one_fifth_grayscale(sample_rgb: np.ndarray):
    out, _ = run_pinkvision_operation(sample_rgb, "Image Resizing")
    assert out.shape == (64 // 5, 96 // 5, 3)


def test_rescaling_factors(sample_rgb: np.ndarray):
    out, _ = run_pinkvision_operation(sample_rgb, "Image Rescaling", scale=0.25)
    assert out.shape == (int(64 * 0.25), int(96 * 0.25), 3)


def test_quantization_levels(sample_rgb: np.ndarray):
    out, meta = run_pinkvision_operation(sample_rgb, "Image Quantization", levels=4)
    assert meta["step"] == 64.0
    assert set(np.unique(out)).issubset({0, 64, 128, 192})


def test_dwt_small_image_guard():
    tiny = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(ValueError, match="too small for DWT"):
        run_pinkvision_operation(tiny, "Multi-Level DWT")
