"""Deterministic Equivalent Python Code generators synchronized with backend parameters."""

from typing import Any, Dict, List


def code_pinkvision(operation: str, params: Dict[str, Any]) -> str:
    """Return exact Python code reflecting the selected PinkVision classic operation."""
    header = "import cv2\nimport pywt\nimport numpy as np\n\nrgb = cv2.cvtColor(cv2.imread('image.png'), cv2.COLOR_BGR2RGB)\nbgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)\n\n"
    if operation == "RGB to CMY":
        body = (
            "image = rgb.astype(np.float32) / 255.0\n"
            "R, G, B = cv2.split(image)\n"
            "C, M, Y = 1 - R, 1 - G, 1 - B\n"
            "processed = (cv2.merge([C, M, Y]) * 255).clip(0, 255).astype(np.uint8)"
        )
    elif operation == "RGB to CMYK":
        body = (
            "image = rgb.astype(np.float32) / 255.0\n"
            "R, G, B = cv2.split(image)\n"
            "K = 1 - np.maximum(np.maximum(R, G), B)\n"
            "denom = np.maximum(1 - K, 1e-10)\n"
            "C = (1 - R - K) / denom\n"
            "M = (1 - G - K) / denom\n"
            "Y = (1 - B - K) / denom"
        )
    elif operation == "RGB to HSV":
        body = (
            "hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)\n"
            "H, S, V = cv2.split(hsv)\n"
            "full = np.full_like(H, 255)\n"
            "h_colored = cv2.cvtColor(cv2.merge([H, full, full]), cv2.COLOR_HSV2RGB)"
        )
    elif operation == "DWT Decomposition":
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            "cA, (cH, cV, cD) = pywt.dwt2(gray, 'db5')"
        )
    elif operation == "DWT Reconstruction":
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            "coeffs = pywt.dwt2(gray, 'db5')\n"
            "reconstructed = pywt.idwt2(coeffs, 'db5')[:gray.shape[0], :gray.shape[1]]\n"
            "processed = cv2.cvtColor(np.clip(reconstructed, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2RGB)"
        )
    elif operation == "Multi-Level DWT":
        lvl = params.get("level", 3)
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            "max_level = pywt.dwtn_max_level(gray.shape, 'db5')\n"
            f"level = min(3, max_level)  # resolved level={lvl}\n"
            "coeffs = pywt.wavedec2(gray, 'db5', level=level)\n"
            "cA, (cH, cV, cD) = coeffs[0], coeffs[1]"
        )
    elif operation == "Multi-Level Reconstruction":
        lvl = params.get("level", 3)
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            f"coeffs = pywt.wavedec2(gray, 'db5', level={lvl})\n"
            "reconstructed = pywt.waverec2(coeffs, 'db5')[:gray.shape[0], :gray.shape[1]]\n"
            "processed = cv2.cvtColor(np.clip(reconstructed, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2RGB)"
        )
    elif operation == "Image Cropping":
        c = params.get("crop", {})
        body = f"processed = rgb[{c.get('y1', 50)}:{c.get('y2', 300)}, {c.get('x1', 50)}:{c.get('x2', 300)}].copy()"
    elif operation == "Image Resizing":
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            "rows, cols = gray.shape\n"
            "resized = cv2.resize(gray, (max(1, cols // 5), max(1, rows // 5)), interpolation=cv2.INTER_AREA)\n"
            "processed = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)"
        )
    elif operation == "Image Rescaling":
        sc = params.get("scale", 0.5)
        body = (
            "gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)\n"
            "rows, cols = gray.shape\n"
            f"scale = {sc}\n"
            "resized = cv2.resize(gray, (max(1, int(cols * scale)), max(1, int(rows * scale))), interpolation=cv2.INTER_AREA)\n"
            "processed = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)"
        )
    else:  # Image Quantization
        lv = params.get("levels", 32)
        body = (
            f"levels = {lv}\n"
            "step = 256.0 / levels\n"
            "processed = (np.floor(rgb.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)"
        )
    return header + body


def code_oop_inspect(shape: List[int], x: int, y: int, rgb: List[int], bgr: List[int]) -> str:
    return (
        "import cv2\nimport numpy as np\n\n"
        "img_bgr = cv2.imread('image.png')\n"
        "img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)\n"
        f"print('Shape:', img_rgb.shape)  # {tuple(shape)}\n"
        f"# Selected pixel [y={y}, x={x}]\n"
        f"pixel_rgb = img_rgb[{y}, {x}]  # {rgb}\n"
        f"pixel_bgr = img_bgr[{y}, {x}]  # {bgr}"
    )


def code_oop_pipeline(steps: List[Dict[str, Any]]) -> str:
    base = (
        "from abc import ABC, abstractmethod\nimport cv2\nimport numpy as np\n\n"
        "class ImageFilter(ABC):\n"
        "    @abstractmethod\n"
        "    def apply(self, img: np.ndarray) -> np.ndarray: ...\n\n"
        "class GrayscaleFilter(ImageFilter):\n"
        "    def apply(self, img):\n"
        "        return img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)\n\n"
        "class InvertFilter(ImageFilter):\n"
        "    def apply(self, img): return 255 - img\n\n"
        "class ThresholdFilter(ImageFilter):\n"
        "    def __init__(self, t=127): self.t = t\n"
        "    def apply(self, img):\n"
        "        gray = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)\n"
        "        return cv2.threshold(gray, self.t, 255, cv2.THRESH_BINARY)[1]\n\n"
        "class RotateFilter(ImageFilter):\n"
        "    def __init__(self, angle=90): self.angle = angle\n"
        "    def apply(self, img): return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)\n\n"
        "class QuantizeFilter(ImageFilter):\n"
        "    def __init__(self, bits=4): self.bits = bits\n"
        "    def apply(self, img):\n"
        "        step = 256.0 / (2 ** self.bits)\n"
        "        return (np.floor(img.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)\n\n"
    )
    insts = []
    for s in steps:
        t = s["type"]
        p = s.get("params", {})
        if t == "grayscale":
            insts.append("GrayscaleFilter()")
        elif t == "invert":
            insts.append("InvertFilter()")
        elif t == "threshold":
            insts.append(f"ThresholdFilter(t={p.get('threshold', 127)})")
        elif t == "rotate":
            insts.append(f"RotateFilter(angle={p.get('angle', 90)})")
        elif t == "quantize":
            insts.append(f"QuantizeFilter(bits={p.get('bits', 4)})")
    joined = ", ".join(insts)
    return (
        base
        + f"pipeline = [{joined}]\n"
        + "current = img_rgb.copy()\n"
        + "for f in pipeline:\n"
        + "    current = f.apply(current)\n"
        + "    print(type(f).__name__, '->', current.shape)"
    )


def code_sound(freq: float, fs: float, gain: float, bits: int) -> str:
    return (
        "import numpy as np\n\n"
        f"f = {freq}          # Signal frequency (Hz)\n"
        f"fs = {fs}         # Sampling rate (Hz)\n"
        f"gain = {gain}       # Gain multiplier\n"
        f"bits = {bits}         # Quantization bit depth (levels = {2 ** bits})\n\n"
        "t_s = np.arange(0, 1.0, 1.0 / fs)\n"
        "y_s = np.clip(gain * np.sin(2 * np.pi * f * t_s), -1.0, 1.0)\n"
        "levels = 2 ** bits\n"
        "q_idx = np.round((y_s + 1.0) / 2.0 * (levels - 1))\n"
        "y_q = (q_idx / (levels - 1)) * 2.0 - 1.0\n"
        "mse = float(np.mean((y_s - y_q) ** 2))\n"
        "nyquist_ok = fs > 2 * f"
    )


def code_image_basics(mode: str, params: Dict[str, Any], out_w: int, out_h: int) -> str:
    head = "import cv2\nimport numpy as np\n\nimg_bgr = cv2.imread('image.png')\nimg_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)\n"
    if mode == "grayscale":
        return head + "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)"
    if mode == "threshold":
        t = params.get("threshold", 127)
        return head + f"gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)\n_, binary = cv2.threshold(gray, {t}, 255, cv2.THRESH_BINARY)"
    if mode == "crop":
        c = params["crop"]
        return head + f"cropped = img_rgb[{c['y1']}:{c['y2']}, {c['x1']}:{c['x2']}].copy()"
    if mode == "resize":
        pct = params.get("scale_pct", 50)
        return head + f"# Scale: {pct}% -> output ({out_w}x{out_h})\nresized = cv2.resize(img_rgb, ({out_w}, {out_h}), interpolation=cv2.INTER_AREA)"
    if mode == "rotate":
        ang = params.get("angle", 90)
        code_map = {
            0: "rotated = img_rgb.copy()",
            90: "rotated = cv2.rotate(img_rgb, cv2.ROTATE_90_CLOCKWISE)",
            180: "rotated = cv2.rotate(img_rgb, cv2.ROTATE_180)",
            270: "rotated = cv2.rotate(img_rgb, cv2.ROTATE_90_COUNTERCLOCKWISE)",
        }
        return head + code_map.get(ang, "rotated = img_rgb.copy()")
    if mode == "bgr_trap":
        return "import cv2\nimg_bgr = cv2.imread('image.png')\n# Trap: displaying BGR directly without cvtColor swaps R and B!\n# Fix: img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)"
    return head + "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)"


def code_histogram(mode: str, bins: int, rect: Dict[str, int]) -> str:
    return (
        "import cv2\nimport numpy as np\n\n"
        "img_rgb = cv2.cvtColor(cv2.imread('image.png'), cv2.COLOR_BGR2RGB)\n"
        "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)\n"
        "mask = np.zeros(gray.shape, dtype=np.uint8)\n"
        f"mask[{rect['y1']}:{rect['y2']}, {rect['x1']}:{rect['x2']}] = 255\n"
        f"hist = cv2.calcHist([gray], [0], mask, [{bins}], [0, 256])\n"
        f"# Mode: {mode} | Verify: int(hist.sum()) == int(np.count_nonzero(mask))"
    )


def code_color_models(mode: str) -> str:
    base = "import cv2\nimport numpy as np\n\nrgb = cv2.cvtColor(cv2.imread('image.png'), cv2.COLOR_BGR2RGB)\n"
    if mode == "cmy":
        return base + "rgb_f = rgb.astype(np.float32) / 255.0\ncmy = 1.0 - rgb_f"
    if mode == "hsv":
        return base + "hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)\nH, S, V = cv2.split(hsv)"
    return (
        base
        + "rgb_f = rgb.astype(np.float32) / 255.0\nR, G, B = cv2.split(rgb_f)\n"
        + "K = 1.0 - np.maximum(np.maximum(R, G), B)\n"
        + "denom = np.maximum(1.0 - K, 1e-10)\n"
        + "C, M, Y = (1 - R - K) / denom, (1 - G - K) / denom, (1 - B - K) / denom\n"
        + "# Lossless check: R_rec = (1 - C) * (1 - K)"
    )


def code_quantization(bits: int) -> str:
    levels = 2 ** bits
    return (
        "import numpy as np\n\n"
        f"bits = {bits}\n"
        f"levels = 2 ** bits  # {levels} levels\n"
        "step = 256.0 / levels\n"
        "quantized = (np.floor(img_rgb.astype(np.float32) / step) * step).clip(0, 255).astype(np.uint8)\n"
        "mse = float(np.mean((img_rgb.astype(np.float64) - quantized.astype(np.float64)) ** 2))"
    )


def code_dct(threshold: float, row: int, col: int) -> str:
    return (
        "import cv2\nimport numpy as np\n\n"
        "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)\n"
        "h, w = (gray.shape[0] // 8) * 8, (gray.shape[1] // 8) * 8\n"
        "aligned = gray[:h, :w].astype(np.float32) - 128.0\n"
        f"T = {threshold}\n"
        "# For each 8x8 block:\n"
        "dct_blk = cv2.dct(block)  # -> threshold: dct_blk[np.abs(dct_blk) < T] = 0\n"
        "rec_blk = cv2.idct(dct_blk) + 128.0\n"
        f"# Inspected 8x8 block: row={row}, col={col} (pixels y={row*8}..{row*8+7}, x={col*8}..{col*8+7})"
    )


def code_wavelet(wavelet: str, level: int, threshold: float) -> str:
    return (
        "import pywt\nimport numpy as np\n\n"
        "gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)\n"
        f"coeffs = pywt.wavedec2(gray, '{wavelet}', level={level})\n"
        f"T = {threshold}\n"
        "if T > 0:\n"
        "    coeffs = [coeffs[0]] + [tuple(np.where(np.abs(d) < T, 0, d) for d in detail) for detail in coeffs[1:]]\n"
        f"reconstructed = pywt.waverec2(coeffs, '{wavelet}')[:gray.shape[0], :gray.shape[1]]"
    )
