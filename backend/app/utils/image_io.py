"""Image decoding, validation, and encoding helpers."""

import base64
import io
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from ..config import ALLOWED_IMAGE_FORMATS, MAX_UPLOAD_BYTES


class ImageValidationError(ValueError):
    """Raised when uploaded or requested image data is invalid."""


def decode_upload_bytes(raw_bytes: bytes) -> np.ndarray:
    """Decode raw uploaded bytes into an RGB uint8 NumPy array."""
    if not raw_bytes:
        raise ImageValidationError("Uploaded file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        mb = MAX_UPLOAD_BYTES // (1024 * 1024)
        raise ImageValidationError(f"Image exceeds maximum upload size of {mb} MB.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            fmt = (img.format or "").upper()
            if fmt and fmt not in ALLOWED_IMAGE_FORMATS:
                raise ImageValidationError(
                    f"Unsupported image format '{fmt}'. Allowed: {', '.join(sorted(ALLOWED_IMAGE_FORMATS))}."
                )
            img = ImageOps.exif_transpose(img).convert("RGB")
            return np.array(img, dtype=np.uint8)
    except UnidentifiedImageError as exc:
        raise ImageValidationError("File could not be decoded as a valid image.") from exc


def ensure_rgb_uint8(arr: np.ndarray) -> np.ndarray:
    """Convert grayscale or float image arrays into contiguous RGB uint8 for encoding."""
    if arr.ndim == 2:
        arr = np.stack([arr, arr, arr], axis=-1)
    elif arr.ndim == 3 and arr.shape[2] == 1:
        arr = np.repeat(arr, 3, axis=2)
    elif arr.ndim == 3 and arr.shape[2] == 4:
        arr = arr[:, :, :3]

    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(arr)


def encode_png_bytes(rgb: np.ndarray) -> bytes:
    """Encode an RGB (or grayscale) NumPy array into PNG bytes."""
    normalized = ensure_rgb_uint8(rgb)
    buf = io.BytesIO()
    Image.fromarray(normalized).save(buf, format="PNG")
    return buf.getvalue()


def encode_png_data_uri(rgb: np.ndarray) -> str:
    """Encode an RGB (or grayscale) NumPy array into a PNG base64 data URI."""
    png_bytes = encode_png_bytes(rgb)
    b64 = base64.b64encode(png_bytes).decode("ascii")
    return f"data:image/png;base64,{b64}"
