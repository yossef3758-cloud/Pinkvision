"""Exact preservation of the 11 operations from PinkVision_Image_Processing_Studio.ipynb.txt.

Every mathematical formula, interpolation flag, normalization, label text, and
error condition matches the original Colab notebook verbatim while running as
stateless pure functions suitable for FastAPI.
"""

from typing import Any, Dict, Tuple
import cv2
import numpy as np
import pywt

from ..schemas.common import CropRect
from ..utils.metrics import compute_mse, compute_psnr


PINKVISION_OPERATION_CATALOG = [
    {
        "name": "RGB to CMY",
        "category": "Color Models",
        "description": "Subtractive Cyan, Magenta, Yellow conversion: C=1-R, M=1-G, Y=1-B.",
        "controls": [],
    },
    {
        "name": "RGB to CMYK",
        "category": "Color Models",
        "description": "4-channel CMYK ink separation with Black (K) key plate in an ink-tinted 2x2 grid.",
        "controls": [],
    },
    {
        "name": "RGB to HSV",
        "category": "Color Models",
        "description": "Hue, Saturation, Value decomposition displayed alongside the Original in a 2x2 grid.",
        "controls": [],
    },
    {
        "name": "DWT Decomposition",
        "category": "Wavelet Transforms",
        "description": "Single-level 2D Discrete Wavelet Transform using Daubechies 5 (db5) into cA, cH, cV, cD.",
        "controls": [],
    },
    {
        "name": "DWT Reconstruction",
        "category": "Wavelet Transforms",
        "description": "Single-level DWT followed by inverse DWT (idwt2) reconstruction using db5.",
        "controls": [],
    },
    {
        "name": "Multi-Level DWT",
        "category": "Wavelet Transforms",
        "description": "Multi-level wavedec2 decomposition (up to level 3 based on dwtn_max_level) using db5.",
        "controls": [],
    },
    {
        "name": "Multi-Level Reconstruction",
        "category": "Wavelet Transforms",
        "description": "Multi-level wavedec2 followed by waverec2 reconstruction using db5.",
        "controls": [],
    },
    {
        "name": "Image Cropping",
        "category": "Geometry & Resampling",
        "description": "Exact spatial NumPy slice rgb[y1:y2, x1:x2] validated against image bounds.",
        "controls": ["crop"],
    },
    {
        "name": "Image Resizing",
        "category": "Geometry & Resampling",
        "description": "Fixed 1/5th grayscale downsampling (columns // 5, rows // 5) with cv2.INTER_AREA.",
        "controls": [],
    },
    {
        "name": "Image Rescaling",
        "category": "Geometry & Resampling",
        "description": "Grayscale rescaling by 25%, 50%, or 75% using cv2.INTER_AREA.",
        "controls": ["scale"],
    },
    {
        "name": "Image Quantization",
        "category": "Quantization",
        "description": "Uniform intensity level quantization (32, 16, 8, or 4 levels) via floor(rgb/step)*step.",
        "controls": ["levels"],
    },
]


def wavelet_display(
    cA: np.ndarray, cH: np.ndarray, cV: np.ndarray, cD: np.ndarray
) -> np.ndarray:
    """Exact port of notebook Section 2: wavelet_display(cA, cH, cV, cD)."""
    components = [cA, cH, cV, cD]
    names = ["Approximation", "Horizontal", "Vertical", "Diagonal"]
    images = []

    for component, name in zip(components, names):
        img = cv2.normalize(component, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        img = cv2.resize(img, (300, 200))
        cv2.putText(
            img,
            name,
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            255,
            1,
        )
        images.append(img)

    top = np.hstack((images[0], images[1]))
    bottom = np.hstack((images[2], images[3]))
    result = np.vstack((top, bottom))
    return cv2.cvtColor(result, cv2.COLOR_GRAY2RGB)


def channels_grid(tiles: list[np.ndarray], names: list[str]) -> np.ndarray:
    """Exact port of notebook helper: channels_grid(tiles, names)."""
    out = []
    for tile, name in zip(tiles, names):
        tile = np.ascontiguousarray(tile.copy())
        cv2.putText(tile, name, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(
            tile, name, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2
        )
        out.append(tile)
    top = np.hstack((out[0], out[1]))
    bottom = np.hstack((out[2], out[3]))
    return np.vstack((top, bottom))


def run_pinkvision_operation(
    original_rgb: np.ndarray,
    operation: str,
    crop: CropRect | None = None,
    scale: float = 0.5,
    levels: int = 32,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Execute one of the 11 PinkVision notebook operations without altering its math."""
    rgb = original_rgb.copy()
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    h, w = rgb.shape[:2]
    meta: Dict[str, Any] = {
        "input_shape": [int(h), int(w), int(rgb.shape[2])],
        "operation": operation,
    }

    if operation == "RGB to CMY":
        image = rgb.astype(np.float32) / 255.0
        R, G, B = cv2.split(image)
        C = 1 - R
        M = 1 - G
        Y = 1 - B
        cmy_image = cv2.merge([C, M, Y])
        processed_image = (cmy_image * 255).clip(0, 255).astype(np.uint8)
        meta.update(
            {
                "mean_c": round(float(np.mean(C)) * 100.0, 2),
                "mean_m": round(float(np.mean(M)) * 100.0, 2),
                "mean_y": round(float(np.mean(Y)) * 100.0, 2),
            }
        )

    elif operation == "RGB to CMYK":
        image = rgb.astype(np.float32) / 255.0
        R, G, B = cv2.split(image)
        K = 1 - np.maximum(np.maximum(R, G), B)
        denominator = np.maximum(1 - K, 1e-10)
        C = (1 - R - K) / denominator
        M = (1 - G - K) / denominator
        Y = (1 - B - K) / denominator
        _ = cv2.merge([C, M, Y, K])
        one = np.ones_like(C)
        tiles = [
            cv2.merge([1 - C, one, one]),
            cv2.merge([one, 1 - M, one]),
            cv2.merge([one, one, 1 - Y]),
            cv2.merge([1 - K, 1 - K, 1 - K]),
        ]
        tiles = [(t * 255).clip(0, 255).astype(np.uint8) for t in tiles]
        processed_image = channels_grid(
            tiles, ["C (Cyan)", "M (Magenta)", "Y (Yellow)", "K (Black)"]
        )
        meta.update(
            {
                "mean_c": round(float(np.mean(C)) * 100.0, 2),
                "mean_m": round(float(np.mean(M)) * 100.0, 2),
                "mean_y": round(float(np.mean(Y)) * 100.0, 2),
                "mean_k": round(float(np.mean(K)) * 100.0, 2),
            }
        )

    elif operation == "RGB to HSV":
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        H, S, V = cv2.split(hsv)
        full = np.full_like(H, 255)
        h_colored = cv2.cvtColor(cv2.merge([H, full, full]), cv2.COLOR_HSV2RGB)
        s_gray = cv2.cvtColor(S, cv2.COLOR_GRAY2RGB)
        v_gray = cv2.cvtColor(V, cv2.COLOR_GRAY2RGB)
        processed_image = channels_grid(
            [rgb, h_colored, s_gray, v_gray],
            ["Original", "H (Hue)", "S (Saturation)", "V (Value)"],
        )
        meta.update(
            {
                "mean_hue_deg": round(float(np.mean(H)) * 2.0, 1),
                "mean_saturation": round(float(np.mean(S)) / 255.0 * 100.0, 1),
                "mean_value": round(float(np.mean(V)) / 255.0 * 100.0, 1),
            }
        )

    elif operation == "DWT Decomposition":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        cA, (cH, cV, cD) = pywt.dwt2(gray, "db5")
        processed_image = wavelet_display(cA, cH, cV, cD)
        meta.update(
            {
                "wavelet": "db5",
                "level": 1,
                "subband_shape": [int(cA.shape[0]), int(cA.shape[1])],
            }
        )

    elif operation == "DWT Reconstruction":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        coefficients = pywt.dwt2(gray, "db5")
        reconstructed = pywt.idwt2(coefficients, "db5")
        reconstructed = reconstructed[: gray.shape[0], : gray.shape[1]]
        reconstructed = np.clip(reconstructed, 0, 255).astype(np.uint8)
        processed_image = cv2.cvtColor(reconstructed, cv2.COLOR_GRAY2RGB)
        psnr = compute_psnr(gray, reconstructed)
        meta.update(
            {
                "wavelet": "db5",
                "level": 1,
                "mse": round(compute_mse(gray, reconstructed), 6),
                "psnr_db": None if psnr is None else round(psnr, 2),
            }
        )

    elif operation == "Multi-Level DWT":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        max_level = pywt.dwtn_max_level(gray.shape, "db5")
        level = min(3, max_level)
        if level < 1:
            raise ValueError("Image is too small for DWT.")
        coefficients = pywt.wavedec2(gray, "db5", level=level)
        cA = coefficients[0]
        cH, cV, cD = coefficients[1]
        processed_image = wavelet_display(cA, cH, cV, cD)
        meta.update(
            {
                "wavelet": "db5",
                "level": int(level),
                "max_level": int(max_level),
                "subband_shape": [int(cA.shape[0]), int(cA.shape[1])],
            }
        )

    elif operation == "Multi-Level Reconstruction":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        max_level = pywt.dwtn_max_level(gray.shape, "db5")
        level = min(3, max_level)
        if level < 1:
            raise ValueError("Image is too small for DWT.")
        coefficients = pywt.wavedec2(gray, "db5", level=level)
        reconstructed = pywt.waverec2(coefficients, "db5")
        reconstructed = reconstructed[: gray.shape[0], : gray.shape[1]]
        reconstructed = np.clip(reconstructed, 0, 255).astype(np.uint8)
        processed_image = cv2.cvtColor(reconstructed, cv2.COLOR_GRAY2RGB)
        psnr = compute_psnr(gray, reconstructed)
        meta.update(
            {
                "wavelet": "db5",
                "level": int(level),
                "max_level": int(max_level),
                "mse": round(compute_mse(gray, reconstructed), 6),
                "psnr_db": None if psnr is None else round(psnr, 2),
            }
        )

    elif operation == "Image Cropping":
        rect = crop or CropRect(x1=50, y1=50, x2=min(300, w), y2=min(300, h))
        x1, y1, x2, y2 = rect.x1, rect.y1, rect.x2, rect.y2
        height, width = rgb.shape[:2]
        if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
            raise ValueError(
                f"Invalid crop coordinates! Width={width}, Height={height}"
            )
        processed_image = rgb[y1:y2, x1:x2].copy()
        meta.update({"crop_rect": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}})

    elif operation == "Image Resizing":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        rows, columns = gray.shape
        resized = cv2.resize(
            gray,
            (max(1, columns // 5), max(1, rows // 5)),
            interpolation=cv2.INTER_AREA,
        )
        processed_image = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)
        meta.update({"factor": "1/5 (20%)", "interpolation": "cv2.INTER_AREA"})

    elif operation == "Image Rescaling":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        rows, columns = gray.shape
        resized = cv2.resize(
            gray,
            (max(1, int(columns * scale)), max(1, int(rows * scale))),
            interpolation=cv2.INTER_AREA,
        )
        processed_image = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)
        meta.update({"scale": scale, "interpolation": "cv2.INTER_AREA"})

    elif operation == "Image Quantization":
        levels_int = int(levels)
        step = 256.0 / levels_int
        processed_image = (
            np.floor(rgb.astype(np.float32) / step) * step
        ).clip(0, 255).astype(np.uint8)
        psnr = compute_psnr(rgb, processed_image)
        meta.update(
            {
                "levels": levels_int,
                "step": step,
                "mse": round(compute_mse(rgb, processed_image), 4),
                "psnr_db": None if psnr is None else round(psnr, 2),
            }
        )

    else:
        raise ValueError(f"Unsupported PinkVision operation: '{operation}'")

    out_h, out_w = processed_image.shape[:2]
    out_c = 1 if processed_image.ndim == 2 else processed_image.shape[2]
    meta["output_shape"] = [int(out_h), int(out_w), int(out_c)]
    return processed_image, meta
