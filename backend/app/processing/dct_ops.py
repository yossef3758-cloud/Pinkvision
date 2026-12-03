"""Lab 7: 8x8 Block 2D DCT & IDCT Compression + Interactive Block Inspector."""

from typing import Any, Dict
import cv2
import numpy as np

from ..utils.metrics import compute_mse, compute_psnr


def run_dct_compression(
    rgb: np.ndarray, threshold: float, block_row: int, block_col: int
) -> Dict[str, Any]:
    """Perform 8x8 block DCT, hard thresholding, IDCT reconstruction, and block inspection."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    h = (gray.shape[0] // 8) * 8
    w = (gray.shape[1] // 8) * 8
    if h < 8 or w < 8:
        raise ValueError("Image must be at least 8x8 pixels for 8x8 block DCT.")

    aligned = gray[:h, :w]
    shifted = aligned.astype(np.float32) - 128.0

    dct_full = np.zeros_like(shifted, dtype=np.float32)
    dct_thresh = np.zeros_like(shifted, dtype=np.float32)
    reconstructed_f = np.zeros_like(shifted, dtype=np.float32)

    max_rows = h // 8
    max_cols = w // 8
    sel_r = max(0, min(max_rows - 1, int(block_row)))
    sel_c = max(0, min(max_cols - 1, int(block_col)))

    for r in range(0, h, 8):
        for c in range(0, w, 8):
            blk = shifted[r : r + 8, c : c + 8]
            d = cv2.dct(blk)
            dct_full[r : r + 8, c : c + 8] = d
            dt = d.copy()
            if threshold > 0:
                dt[np.abs(dt) < threshold] = 0.0
            dct_thresh[r : r + 8, c : c + 8] = dt
            reconstructed_f[r : r + 8, c : c + 8] = cv2.idct(dt) + 128.0

    reconstructed = np.clip(np.rint(reconstructed_f), 0, 255).astype(np.uint8)

    # Log magnitude spectrum visualization
    spec = np.log1p(np.abs(dct_thresh))
    spec_norm = cv2.normalize(spec, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    spec_color = cv2.applyColorMap(spec_norm, cv2.COLORMAP_MAGMA)
    spec_rgb = cv2.cvtColor(spec_color, cv2.COLOR_BGR2RGB)

    # Highlight inspected 8x8 block on aligned & reconstructed views
    y0, y1 = sel_r * 8, sel_r * 8 + 8
    x0, x1 = sel_c * 8, sel_c * 8 + 8

    zeros_before = int(np.sum(np.abs(dct_full) < 1e-6))
    zeros_after = int(np.sum(dct_thresh == 0.0))
    total_coeffs = int(dct_thresh.size)
    sparsity_pct = round((zeros_after / total_coeffs) * 100.0, 1)

    mse = compute_mse(aligned, reconstructed)
    psnr = compute_psnr(aligned, reconstructed)

    block_dct = dct_thresh[y0:y1, x0:x1]
    block_pix = reconstructed[y0:y1, x0:x1]

    return {
        "aligned_rgb": cv2.cvtColor(aligned, cv2.COLOR_GRAY2RGB),
        "spectrum_rgb": spec_rgb,
        "reconstructed_rgb": cv2.cvtColor(reconstructed, cv2.COLOR_GRAY2RGB),
        "block_data": {
            "row": sel_r,
            "col": sel_c,
            "max_rows": max_rows,
            "max_cols": max_cols,
            "pixel_bounds": {"y1": y0, "y2": y1 - 1, "x1": x0, "x2": x1 - 1},
            "dct_8x8": [[round(float(v), 1) for v in row] for row in block_dct],
            "pixels_8x8": [[int(v) for v in row] for row in block_pix],
        },
        "metrics": {
            "aligned_shape": [int(h), int(w)],
            "total_coeffs": total_coeffs,
            "zeros_before": zeros_before,
            "zeros_after": zeros_after,
            "sparsity_pct": sparsity_pct,
            "mse": round(mse, 2),
            "psnr_db": None if psnr is None else round(psnr, 2),
        },
    }
