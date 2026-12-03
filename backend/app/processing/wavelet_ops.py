"""Lab 8: 2D Wavelet Transform (Haar & db5, Multi-Level, Detail Thresholding & 2x2 Haar)."""

from typing import Any, Dict, List
import cv2
import numpy as np
import pywt

from ..utils.metrics import compute_mse, compute_psnr


def _norm_tile(arr: np.ndarray, size: tuple[int, int] | None = None) -> np.ndarray:
    norm = cv2.normalize(arr.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    if size is not None:
        norm = cv2.resize(norm, size, interpolation=cv2.INTER_AREA)
    return norm


def _build_pyramid(coeffs: list) -> np.ndarray:
    """Build standard recursive Mallat 2D DWT pyramid canvas."""
    cA = _norm_tile(coeffs[0])
    current = cA
    for detail in coeffs[1:]:
        cH, cV, cD = detail
        h, w = cH.shape
        tl = cv2.resize(current, (w, h), interpolation=cv2.INTER_AREA)
        tr = _norm_tile(cH, (w, h))
        bl = _norm_tile(cV, (w, h))
        br = _norm_tile(cD, (w, h))
        # Subtle divider lines
        top = np.hstack([tl, tr])
        bottom = np.hstack([bl, br])
        current = np.vstack([top, bottom])
        cv2.line(current, (w, 0), (w, current.shape[0] - 1), 255, 1)
        cv2.line(current, (0, h), (current.shape[1] - 1, h), 255, 1)
    return cv2.cvtColor(current, cv2.COLOR_GRAY2RGB)


def _build_4band_grid(cA: np.ndarray, cH: np.ndarray, cV: np.ndarray, cD: np.ndarray) -> np.ndarray:
    """Render labeled 2x2 cA, cH, cV, cD grid."""
    labels = ["cA (Approx)", "cH (Horiz)", "cV (Vert)", "cD (Diag)"]
    tiles = []
    for band, label in zip([cA, cH, cV, cD], labels):
        t = _norm_tile(band, (300, 200))
        t_rgb = cv2.cvtColor(t, cv2.COLOR_GRAY2RGB)
        cv2.putText(t_rgb, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (20, 10, 35), 3)
        cv2.putText(t_rgb, label, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 225, 240), 1)
        tiles.append(t_rgb)
    return np.vstack([np.hstack([tiles[0], tiles[1]]), np.hstack([tiles[2], tiles[3]])])


def run_wavelet_lab(
    rgb: np.ndarray,
    wavelet: str,
    level: int,
    threshold: float,
    view_mode: str,
) -> Dict[str, Any]:
    """Execute single/multi-level DWT, detail thresholding, and IDWT reconstruction."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    max_level = pywt.dwtn_max_level(gray.shape, wavelet)
    if max_level < 1:
        raise ValueError(f"Image is too small for '{wavelet}' wavelet transform.")
    eff_level = min(int(level), int(max_level))

    coeffs = pywt.wavedec2(gray.astype(np.float32), wavelet, level=eff_level)

    total_details = 0
    zeroed_details = 0
    thresh_coeffs: list[Any] = [coeffs[0]]
    for cH, cV, cD in coeffs[1:]:
        new_tuple = []
        for band in (cH, cV, cD):
            total_details += band.size
            if threshold > 0:
                b_t = np.where(np.abs(band) < threshold, 0.0, band)
            else:
                b_t = band
            zeroed_details += int(np.sum(b_t == 0.0))
            new_tuple.append(b_t)
        thresh_coeffs.append(tuple(new_tuple))

    reconstructed_f = pywt.waverec2(thresh_coeffs, wavelet)[: gray.shape[0], : gray.shape[1]]
    reconstructed = np.clip(np.rint(reconstructed_f), 0, 255).astype(np.uint8)

    cA = thresh_coeffs[0]
    cH, cV, cD = thresh_coeffs[1]
    subbands_rgb = (
        _build_pyramid(thresh_coeffs)
        if view_mode == "pyramid"
        else _build_4band_grid(cA, cH, cV, cD)
    )

    mse = compute_mse(gray, reconstructed)
    psnr = compute_psnr(gray, reconstructed)
    details_zeroed_pct = round((zeroed_details / max(1, total_details)) * 100.0, 1)

    return {
        "original_gray_rgb": cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB),
        "subbands_rgb": subbands_rgb,
        "reconstructed_rgb": cv2.cvtColor(reconstructed, cv2.COLOR_GRAY2RGB),
        "metrics": {
            "wavelet": wavelet,
            "requested_level": int(level),
            "effective_level": int(eff_level),
            "subband_shape": [int(cA.shape[0]), int(cA.shape[1])],
            "details_zeroed_pct": details_zeroed_pct,
            "mse": round(mse, 4),
            "psnr_db": None if psnr is None else round(psnr, 2),
        },
    }


def compute_haar_2x2(matrix: List[List[float]]) -> Dict[str, Any]:
    """Compute exact 2D Haar DWT on a 2x2 block using pywt.dwt2."""
    if len(matrix) != 2 or len(matrix[0]) != 2 or len(matrix[1]) != 2:
        raise ValueError("Input must be a 2x2 matrix.")
    arr = np.array(matrix, dtype=np.float64)
    cA, (cH, cV, cD) = pywt.dwt2(arr, "haar")
    return {
        "input": [[float(arr[0, 0]), float(arr[0, 1])], [float(arr[1, 0]), float(arr[1, 1])]],
        "cA": round(float(cA[0, 0]), 3),
        "cH": round(float(cH[0, 0]), 3),
        "cV": round(float(cV[0, 0]), 3),
        "cD": round(float(cD[0, 0]), 3),
    }
