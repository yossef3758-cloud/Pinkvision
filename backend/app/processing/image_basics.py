"""Lab 3: Digital Image Processing Basics (Grayscale, Threshold, Crop, Resize, Rotate, BGR Trap)."""

from typing import Any, Dict, Tuple
import cv2
import numpy as np

from ..schemas.common import CropRect


def process_image_basics(
    rgb: np.ndarray,
    mode: str,
    threshold: int,
    scale_pct: int,
    angle: int,
    crop: CropRect,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Run one fundamental spatial/intensity image operation."""
    h, w, c = rgb.shape
    input_shape = [int(h), int(w), int(c)]
    metrics: Dict[str, Any] = {"mode": mode}

    if mode == "grayscale":
        out = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        output_shape = [int(out.shape[0]), int(out.shape[1]), 1]
    elif mode == "threshold":
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        _, out = cv2.threshold(gray, int(threshold), 255, cv2.THRESH_BINARY)
        fg_pct = round(float(np.mean(out == 255)) * 100.0, 2)
        metrics["threshold"] = int(threshold)
        metrics["foreground_pct"] = fg_pct
        output_shape = [int(out.shape[0]), int(out.shape[1]), 1]
    elif mode == "crop":
        if not (0 <= crop.x1 < crop.x2 <= w and 0 <= crop.y1 < crop.y2 <= h):
            raise ValueError(
                f"Invalid crop rectangle ({crop.x1},{crop.y1})->({crop.x2},{crop.y2}) for image {w}x{h}."
            )
        out = rgb[crop.y1 : crop.y2, crop.x1 : crop.x2].copy()
        metrics["crop_rect"] = crop.model_dump()
        output_shape = [int(out.shape[0]), int(out.shape[1]), int(out.shape[2])]
    elif mode == "resize":
        new_w = max(1, int(round(w * (scale_pct / 100.0))))
        new_h = max(1, int(round(h * (scale_pct / 100.0))))
        interp = cv2.INTER_AREA if scale_pct <= 100 else cv2.INTER_CUBIC
        out = cv2.resize(rgb, (new_w, new_h), interpolation=interp)
        metrics["scale_pct"] = int(scale_pct)
        metrics["pixel_ratio_pct"] = round((new_w * new_h) / (w * h) * 100.0, 2)
        output_shape = [int(out.shape[0]), int(out.shape[1]), int(out.shape[2])]
    elif mode == "rotate":
        rot_map = {
            90: cv2.ROTATE_90_CLOCKWISE,
            180: cv2.ROTATE_180,
            270: cv2.ROTATE_90_COUNTERCLOCKWISE,
        }
        out = cv2.rotate(rgb, rot_map[angle]) if angle in rot_map else rgb.copy()
        metrics["angle"] = int(angle)
        output_shape = [int(out.shape[0]), int(out.shape[1]), int(out.shape[2])]
    elif mode == "bgr_trap":
        # Demonstrate what happens if OpenCV BGR array is displayed directly as RGB
        out = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        metrics["note"] = "Red and Blue channels swapped due to missing cv2.COLOR_BGR2RGB."
        output_shape = [int(out.shape[0]), int(out.shape[1]), int(out.shape[2])]
    else:
        raise ValueError(f"Unsupported mode '{mode}'.")

    return out, {
        "input_shape": input_shape,
        "output_shape": output_shape,
        "metrics": metrics,
    }
