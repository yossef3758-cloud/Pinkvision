"""Lab 4: Grayscale/RGB Image Histograms & ROI Masking."""

from typing import Any, Dict, Tuple
import cv2
import numpy as np

from ..schemas.common import CropRect


def analyze_histogram(
    rgb: np.ndarray,
    mode: str,
    bins: int,
    mask_preset: str,
    custom_rect: CropRect,
) -> Dict[str, Any]:
    """Compute masked cv2.calcHist histograms, overlay image, and conservation metrics."""
    h, w = rgb.shape[:2]

    if mask_preset == "full":
        x1, y1, x2, y2 = 0, 0, w, h
    elif mask_preset == "center":
        x1, x2 = w // 4, (3 * w) // 4
        y1, y2 = h // 4, (3 * h) // 4
    elif mask_preset == "top_half":
        x1, y1, x2, y2 = 0, 0, w, h // 2
    elif mask_preset == "custom":
        x1, y1, x2, y2 = custom_rect.x1, custom_rect.y1, custom_rect.x2, custom_rect.y2
        if not (0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
            raise ValueError(
                f"Invalid ROI mask coordinates ({x1},{y1})->({x2},{y2}) for image {w}x{h}."
            )
    else:
        raise ValueError(f"Unknown mask preset: {mask_preset}")

    mask = np.zeros((h, w), dtype=np.uint8)
    mask[y1:y2, x1:x2] = 255

    # Build visual ROI overlay (dimmed outside mask, bright pink-purple frame around ROI)
    overlay = rgb.copy()
    if mask_preset != "full":
        dimmed = (rgb.astype(np.float32) * 0.28).astype(np.uint8)
        dimmed[y1:y2, x1:x2] = rgb[y1:y2, x1:x2]
        overlay = dimmed
        cv2.rectangle(overlay, (x1, y1), (max(x1, x2 - 1), max(y1, y2 - 1)), (236, 72, 153), 2)

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hist_gray = cv2.calcHist([gray], [0], mask, [bins], [0, 256]).flatten()

    hist_r = cv2.calcHist([rgb], [0], mask, [bins], [0, 256]).flatten()
    hist_g = cv2.calcHist([rgb], [1], mask, [bins], [0, 256]).flatten()
    hist_b = cv2.calcHist([rgb], [2], mask, [bins], [0, 256]).flatten()

    bin_edges = np.linspace(0, 256, bins + 1).tolist()
    masked_pixels = int(np.count_nonzero(mask))
    total_pixels = int(h * w)
    hist_sum = int(round(float(hist_gray.sum())))
    masked_vals = gray[mask == 255]
    mean_intensity = round(float(np.mean(masked_vals)), 2) if masked_vals.size > 0 else 0.0

    return {
        "overlay": overlay,
        "resolved_rect": {"x1": int(x1), "y1": int(y1), "x2": int(x2), "y2": int(y2)},
        "hist_data": {
            "bins": int(bins),
            "mode": mode,
            "bin_edges": [round(float(e), 2) for e in bin_edges],
            "gray": [int(v) for v in hist_gray],
            "r": [int(v) for v in hist_r],
            "g": [int(v) for v in hist_g],
            "b": [int(v) for v in hist_b],
        },
        "metrics": {
            "total_pixels": total_pixels,
            "masked_pixels": masked_pixels,
            "hist_sum": hist_sum,
            "conservation_ok": hist_sum == masked_pixels,
            "mean_intensity": mean_intensity,
        },
    }
