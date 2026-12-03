"""Lab 5: CMY, CMYK, HSV Color Models & RGB Single-Pixel Calculator."""

from typing import Any, Dict, List
import cv2
import numpy as np


def _to_uint8_rgb(arr: np.ndarray) -> np.ndarray:
    return (arr * 255.0).clip(0, 255).astype(np.uint8)


def convert_color_models(
    rgb: np.ndarray, mode: str, plate_style: str
) -> Dict[str, Any]:
    """Compute CMY, CMYK, CMYK->RGB reconstruction, or HSV channel images & metrics."""
    rgb_f = rgb.astype(np.float32) / 255.0
    R, G, B = cv2.split(rgb_f)

    # Subtractive CMY
    C_cmy, M_cmy, Y_cmy = 1.0 - R, 1.0 - G, 1.0 - B
    cmy_img = _to_uint8_rgb(cv2.merge([C_cmy, M_cmy, Y_cmy]))

    # Subtractive CMYK with epsilon guard
    K = 1.0 - np.maximum(np.maximum(R, G), B)
    denom = np.maximum(1.0 - K, 1e-10)
    C = (1.0 - R - K) / denom
    M = (1.0 - G - K) / denom
    Y = (1.0 - B - K) / denom

    # Lossless CMYK -> RGB reconstruction verification
    r_rec = (1.0 - C) * (1.0 - K)
    g_rec = (1.0 - M) * (1.0 - K)
    b_rec = (1.0 - Y) * (1.0 - K)
    reconstructed = _to_uint8_rgb(cv2.merge([r_rec, g_rec, b_rec]))
    max_recon_err = int(np.max(np.abs(rgb.astype(np.int16) - reconstructed.astype(np.int16))))

    metrics = {
        "avg_c_pct": round(float(np.mean(C)) * 100.0, 1),
        "avg_m_pct": round(float(np.mean(M)) * 100.0, 1),
        "avg_y_pct": round(float(np.mean(Y)) * 100.0, 1),
        "avg_k_pct": round(float(np.mean(K)) * 100.0, 1),
        "max_recon_error": max_recon_err,
    }

    plates: List[Dict[str, Any]] = []
    one = np.ones_like(C)

    if mode in ("cmyk", "reconstruct_cmyk"):
        if plate_style == "ink_density":
            c_tile = _to_uint8_rgb(cv2.merge([1.0 - C, 1.0 - C, 1.0 - C]))
            m_tile = _to_uint8_rgb(cv2.merge([1.0 - M, 1.0 - M, 1.0 - M]))
            y_tile = _to_uint8_rgb(cv2.merge([1.0 - Y, 1.0 - Y, 1.0 - Y]))
            k_tile = _to_uint8_rgb(cv2.merge([1.0 - K, 1.0 - K, 1.0 - K]))
        else:
            c_tile = _to_uint8_rgb(cv2.merge([1.0 - C, one, one]))
            m_tile = _to_uint8_rgb(cv2.merge([one, 1.0 - M, one]))
            y_tile = _to_uint8_rgb(cv2.merge([one, one, 1.0 - Y]))
            k_tile = _to_uint8_rgb(cv2.merge([1.0 - K, 1.0 - K, 1.0 - K]))
        plates = [
            {"label": "Cyan (C)", "array": c_tile},
            {"label": "Magenta (M)", "array": m_tile},
            {"label": "Yellow (Y)", "array": y_tile},
            {"label": "Black / Key (K)", "array": k_tile},
        ]
        main_img = reconstructed if mode == "reconstruct_cmyk" else cmy_img
    elif mode == "cmy":
        plates = [
            {"label": "Cyan = 1 - R", "array": _to_uint8_rgb(cv2.merge([1.0 - C_cmy, one, one]))},
            {"label": "Magenta = 1 - G", "array": _to_uint8_rgb(cv2.merge([one, 1.0 - M_cmy, one]))},
            {"label": "Yellow = 1 - B", "array": _to_uint8_rgb(cv2.merge([one, one, 1.0 - Y_cmy]))},
            {"label": "CMY Composite", "array": cmy_img},
        ]
        main_img = cmy_img
    elif mode == "hsv":
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        H, S, V = cv2.split(hsv)
        full = np.full_like(H, 255)
        h_colored = cv2.cvtColor(cv2.merge([H, full, full]), cv2.COLOR_HSV2RGB)
        s_gray = cv2.cvtColor(S, cv2.COLOR_GRAY2RGB)
        v_gray = cv2.cvtColor(V, cv2.COLOR_GRAY2RGB)
        plates = [
            {"label": "Hue (H)", "array": h_colored},
            {"label": "Saturation (S)", "array": s_gray},
            {"label": "Value (V)", "array": v_gray},
            {"label": "CMY Negative", "array": cmy_img},
        ]
        main_img = h_colored
    else:
        raise ValueError(f"Unsupported color mode '{mode}'.")

    return {"main_image": main_img, "plates": plates, "metrics": metrics}


def calculate_single_pixel(r: int, g: int, b: int) -> Dict[str, Any]:
    """Convert a single RGB pixel [0..255] into Hex, CMY, CMYK, and HSV."""
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    c_cmy, m_cmy, y_cmy = 1.0 - rf, 1.0 - gf, 1.0 - bf

    k = 1.0 - max(rf, gf, bf)
    denom = max(1.0 - k, 1e-10)
    c = (1.0 - rf - k) / denom
    m = (1.0 - gf - k) / denom
    y = (1.0 - bf - k) / denom

    cmax = max(rf, gf, bf)
    cmin = min(rf, gf, bf)
    delta = cmax - cmin
    if delta == 0:
        h_deg = 0.0
    elif cmax == rf:
        h_deg = 60.0 * (((gf - bf) / delta) % 6)
    elif cmax == gf:
        h_deg = 60.0 * (((bf - rf) / delta) + 2)
    else:
        h_deg = 60.0 * (((rf - gf) / delta) + 4)
    s_pct = 0.0 if cmax == 0 else (delta / cmax) * 100.0
    v_pct = cmax * 100.0

    return {
        "rgb": [r, g, b],
        "hex_color": f"#{r:02X}{g:02X}{b:02X}",
        "cmy": {
            "c": round(c_cmy * 100.0, 1),
            "m": round(m_cmy * 100.0, 1),
            "y": round(y_cmy * 100.0, 1),
        },
        "cmyk": {
            "c": round(c * 100.0, 1),
            "m": round(m * 100.0, 1),
            "y": round(y * 100.0, 1),
            "k": round(k * 100.0, 1),
        },
        "hsv": {
            "h": round(h_deg, 1),
            "s": round(s_pct, 1),
            "v": round(v_pct, 1),
        },
    }
