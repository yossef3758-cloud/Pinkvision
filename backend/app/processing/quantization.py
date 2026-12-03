"""Lab 6: Image Quantization (1-bit to 8-bit) & 1D Array Lab."""

from typing import Any, Dict, List
import numpy as np

from ..utils.metrics import compute_mse, compute_psnr


def quantize_rgb_bits(rgb: np.ndarray, bits: int) -> np.ndarray:
    """Quantize an RGB uint8 image into 2^bits intensity levels per channel."""
    if bits >= 8:
        return rgb.copy()
    levels = 2 ** bits
    step = 256.0 / levels
    # Match floor(rgb / step) * step uniform quantization, scaled cleanly for display
    return (np.floor(rgb.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)


def run_image_quantization(
    rgb: np.ndarray, bits: int, view_mode: str
) -> Dict[str, Any]:
    """Quantize at target bit depth and optionally produce 6-depth comparison grid."""
    quantized = quantize_rgb_bits(rgb, bits)
    levels = 2 ** bits
    mse = compute_mse(rgb, quantized)
    psnr = compute_psnr(rgb, quantized)
    bit_reduction_pct = round(((8 - bits) / 8.0) * 100.0, 1)

    grid_items: List[Dict[str, Any]] = []
    if view_mode == "all_depths":
        for b in (8, 5, 4, 3, 2, 1):
            q_b = quantize_rgb_bits(rgb, b)
            p_b = compute_psnr(rgb, q_b)
            grid_items.append(
                {
                    "bits": b,
                    "levels": 2 ** b,
                    "mse": round(compute_mse(rgb, q_b), 2),
                    "psnr_db": None if p_b is None else round(p_b, 2),
                    "array": q_b,
                }
            )

    return {
        "processed": quantized,
        "depth_grid": grid_items,
        "metrics": {
            "bits": int(bits),
            "levels": int(levels),
            "bit_reduction_pct": bit_reduction_pct,
            "mse": round(mse, 2),
            "psnr_db": None if psnr is None else round(psnr, 2),
        },
    }


def quantize_1d_array(values: List[float]) -> Dict[str, List[float]]:
    """Quantize a 1D numeric array at 3-bit, 2-bit, and 1-bit via np.linspace + np.digitize."""
    arr = np.array(values, dtype=np.float64)
    vmin = float(np.min(arr))
    vmax = float(np.max(arr))

    def _quant(bits: int) -> List[float]:
        if vmax - vmin <= 1e-12:
            return [round(float(v), 2) for v in arr]
        levels = 2 ** bits
        thresholds = np.linspace(vmin, vmax, levels + 1)[1:-1]
        bins = np.digitize(arr, thresholds, right=False)
        palette = np.linspace(vmin, vmax, levels)
        return [round(float(palette[idx]), 2) for idx in bins]

    return {
        "input": [round(float(v), 2) for v in arr],
        "bit_3": _quant(3),
        "bit_2": _quant(2),
        "bit_1": _quant(1),
    }
