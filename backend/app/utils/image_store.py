"""In-memory bounded LRU image cache and built-in sample image generator."""

from collections import OrderedDict
from dataclasses import dataclass
import uuid
import cv2
import numpy as np

from ..config import MAX_CACHED_IMAGES, SAMPLES_DIR
from .image_io import encode_png_bytes, encode_png_data_uri


class ImageNotFoundError(KeyError):
    """Raised when an image_id is missing or expired from cache."""


@dataclass(frozen=True)
class SampleSpec:
    """Definition of a built-in sample image preset."""

    id: str
    name: str
    category: str
    description: str
    filename: str


SAMPLE_SPECS = [
    SampleSpec(
        id="sample_flowers",
        name="Botanical Blooms",
        category="Rich Color & Hue",
        description="Vibrant magenta, coral, violet, and green foliage ideal for HSV, CMYK, and quantization.",
        filename="flowers.png",
    ),
    SampleSpec(
        id="sample_harbor",
        name="Geometric Harbor",
        category="Edges & Architecture",
        description="Sharp architectural contours, masts, and water reflections ideal for DCT, DWT, and cropping.",
        filename="harbor.png",
    ),
    SampleSpec(
        id="sample_lake",
        name="Alpine Horizon",
        category="Smooth Gradients",
        description="Continuous sky-to-lake luminance gradients demonstrating bit-depth banding and false contouring.",
        filename="lake.png",
    ),
    SampleSpec(
        id="sample_grid",
        name="Calibration Pattern",
        category="High-Frequency Test",
        description="Checkerboard, radial rings, color bars, and grayscale ramp for aliasing, DCT, and resize tests.",
        filename="test_grid.png",
    ),
]


def _generate_flowers(width: int = 384, height: int = 288) -> np.ndarray:
    """Create a vibrant botanical test image (H=288, W=384, RGB)."""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    img = np.zeros((height, width, 3), dtype=np.float32)
    # Soft garden bokeh background
    img[:, :, 0] = 28 + 35 * np.sin(x / 75.0) ** 2
    img[:, :, 1] = 68 + 65 * (y / height)
    img[:, :, 2] = 44 + 45 * np.cos(y / 80.0) ** 2
    out = np.clip(img, 0, 255).astype(np.uint8)

    # Foliage stems and leaves
    for sx, sy in [(95, 130), (195, 115), (295, 145), (145, 200), (255, 210)]:
        cv2.line(out, (sx, sy), (sx + 10, height - 1), (34, 138, 62), 6)
        cv2.ellipse(out, (sx - 24, sy + 55), (26, 11), -25, 0, 360, (46, 168, 78), -1)
        cv2.ellipse(out, (sx + 26, sy + 70), (24, 10), 25, 0, 360, (28, 120, 52), -1)

    # Vibrant multi-petal blossoms
    flowers = [
        (95, 120, (236, 48, 128), (255, 210, 64), 34),
        (195, 105, (142, 58, 224), (255, 232, 120), 40),
        (295, 135, (245, 92, 66), (255, 225, 95), 32),
        (145, 195, (250, 148, 42), (120, 40, 90), 28),
        (255, 200, (56, 178, 240), (255, 240, 140), 28),
    ]
    for cx, cy, petal_rgb, center_rgb, radius in flowers:
        for angle in range(0, 360, 45):
            rad = np.deg2rad(angle)
            px = int(cx + np.cos(rad) * (radius * 0.65))
            py = int(cy + np.sin(rad) * (radius * 0.65))
            cv2.circle(out, (px, py), int(radius * 0.48), petal_rgb, -1, cv2.LINE_AA)
        cv2.circle(out, (cx, cy), int(radius * 0.34), center_rgb, -1, cv2.LINE_AA)

    return out


def _generate_harbor(width: int = 384, height: int = 288) -> np.ndarray:
    """Create a crisp architectural harbor scene with sharp edges & reflections."""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    out = np.zeros((height, width, 3), dtype=np.uint8)
    # Sky gradient
    sky_h = int(height * 0.58)
    for row in range(sky_h):
        t = row / max(1, sky_h - 1)
        out[row, :] = [
            int(110 + 115 * t),
            int(155 + 65 * t),
            int(235 - 35 * t),
        ]
    # Water with horizontal ripples
    for row in range(sky_h, height):
        t = (row - sky_h) / max(1, height - sky_h - 1)
        ripple = 12.0 * np.sin((x[row] * 0.14) + row * 0.4)
        out[row, :, 0] = np.clip(28 + 30 * (1 - t) + ripple, 0, 255).astype(np.uint8)
        out[row, :, 1] = np.clip(82 + 45 * (1 - t) + ripple, 0, 255).astype(np.uint8)
        out[row, :, 2] = np.clip(145 + 50 * (1 - t) + ripple, 0, 255).astype(np.uint8)

    # Colorful waterfront buildings
    buildings = [
        (24, 72, 74, sky_h, (224, 96, 128)),
        (78, 52, 132, sky_h, (242, 188, 72)),
        (136, 86, 198, sky_h, (132, 94, 218)),
        (202, 62, 266, sky_h, (238, 122, 78)),
        (272, 92, 354, sky_h, (64, 168, 184)),
    ]
    for x1, y1, x2, y2, color in buildings:
        cv2.rectangle(out, (x1, y1), (x2, y2), color, -1)
        cv2.rectangle(out, (x1, y1), (x2, y2), (32, 24, 48), 2)
        for wy in range(y1 + 12, y2 - 14, 22):
            for wx in range(x1 + 10, x2 - 12, 18):
                cv2.rectangle(out, (wx, wy), (wx + 8, wy + 12), (248, 244, 215), -1)

    # Boat hull and sail
    hull = np.array([[110, 215], [235, 215], [218, 238], [126, 238]], np.int32)
    cv2.fillPoly(out, [hull], (235, 235, 245))
    cv2.line(out, (172, 118), (172, 215), (60, 42, 50), 3)
    sail = np.array([[174, 124], [226, 206], [174, 206]], np.int32)
    cv2.fillPoly(out, [sail], (248, 246, 252))
    return out


def _generate_lake(width: int = 384, height: int = 288) -> np.ndarray:
    """Create a smooth alpine twilight gradient scene ideal for quantization banding."""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    horizon = height * 0.52
    out = np.zeros((height, width, 3), dtype=np.float32)

    # Smooth sky glow centered near sun
    dist = np.sqrt(((x - width * 0.62) / width) ** 2 + ((y - horizon * 0.85) / height) ** 2)
    glow = np.exp(-dist * 4.5)
    t_y = np.clip(y / horizon, 0, 1)

    sky_r = 45 + 150 * t_y + 70 * glow
    sky_g = 32 + 95 * t_y + 95 * glow
    sky_b = 112 + 75 * (1 - t_y) + 40 * glow

    # Smooth lake reflection below horizon
    t_w = np.clip((y - horizon) / max(1.0, height - horizon), 0, 1)
    lake_r = 165 * (1 - t_w) + 25 * t_w + 55 * glow * (1 - t_w * 0.6)
    lake_g = 110 * (1 - t_w) + 38 * t_w + 65 * glow * (1 - t_w * 0.6)
    lake_b = 158 * (1 - t_w) + 82 * t_w + 35 * glow

    mask_sky = y <= horizon
    out[:, :, 0] = np.where(mask_sky, sky_r, lake_r)
    out[:, :, 1] = np.where(mask_sky, sky_g, lake_g)
    out[:, :, 2] = np.where(mask_sky, sky_b, lake_b)

    img = np.clip(out, 0, 255).astype(np.uint8)
    # Soft mountain silhouettes
    ridge1 = np.array(
        [[0, int(horizon)], [68, 96], [148, 128], [238, 84], [322, 122], [width, 102], [width, int(horizon)]],
        np.int32,
    )
    cv2.fillPoly(img, [ridge1], (62, 46, 92))
    return img


def _generate_test_grid(width: int = 384, height: int = 288) -> np.ndarray:
    """Create a high-frequency calibration test chart."""
    out = np.full((height, width, 3), 245, dtype=np.uint8)
    # Top color bars
    colors = [
        (255, 255, 255),
        (255, 235, 59),
        (0, 210, 235),
        (46, 204, 113),
        (236, 72, 153),
        (239, 68, 68),
        (99, 102, 241),
        (24, 16, 36),
    ]
    bar_w = width // len(colors)
    for i, col in enumerate(colors):
        x0 = i * bar_w
        x1 = width if i == len(colors) - 1 else (i + 1) * bar_w
        out[0:72, x0:x1] = col

    # Fine checkerboard (left)
    tile = 8
    for r in range(72, 216, tile):
        for c in range(0, 192, tile):
            if ((r // tile) + (c // tile)) % 2 == 0:
                out[r : r + tile, c : c + tile] = (28, 22, 42)
            else:
                out[r : r + tile, c : c + tile] = (242, 236, 250)

    # Concentric frequency rings (right)
    yy, xx = np.mgrid[72:216, 192:width]
    r_dist = np.sqrt((xx - 288.0) ** 2 + (yy - 144.0) ** 2)
    ring_val = (127.5 + 127.5 * np.sin(r_dist * 0.7)).astype(np.uint8)
    out[72:216, 192:width] = np.stack([ring_val, (ring_val * 0.6).astype(np.uint8), 255 - ring_val // 2], axis=-1)

    # Smooth grayscale ramp (bottom)
    ramp = np.linspace(0, 255, width, dtype=np.uint8)
    out[216:height, :] = np.broadcast_to(ramp[None, :, None], (height - 216, width, 3))
    return out


_SAMPLE_GENERATORS = {
    "sample_flowers": _generate_flowers,
    "sample_harbor": _generate_harbor,
    "sample_lake": _generate_lake,
    "sample_grid": _generate_test_grid,
}


class ImageStore:
    """Thread-safe-enough single-process LRU store for active images and built-in samples."""

    def __init__(self) -> None:
        self._cache: OrderedDict[str, tuple[str, np.ndarray, bool]] = OrderedDict()
        self._samples_loaded = False

    def ensure_samples(self) -> None:
        """Ensure sample PNG files exist on disk and are registered in cache."""
        if self._samples_loaded:
            return
        SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        for spec in SAMPLE_SPECS:
            sample_path = SAMPLES_DIR / spec.filename
            if sample_path.exists():
                raw = sample_path.read_bytes()
                arr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
                rgb = cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)
            else:
                rgb = _SAMPLE_GENERATORS[spec.id]()
                sample_path.write_bytes(encode_png_bytes(rgb))
            self._cache[spec.id] = (spec.filename, rgb, True)
        self._samples_loaded = True

    def put_uploaded(self, filename: str, rgb: np.ndarray) -> str:
        """Store an uploaded RGB image and return a unique image_id."""
        self.ensure_samples()
        image_id = f"img_{uuid.uuid4().hex[:12]}"
        self._cache[image_id] = (filename, np.ascontiguousarray(rgb), False)
        self._cache.move_to_end(image_id)
        self._evict_if_needed()
        return image_id

    def _evict_if_needed(self) -> None:
        """Evict oldest non-sample images when exceeding MAX_CACHED_IMAGES."""
        while len(self._cache) > MAX_CACHED_IMAGES:
            evicted = False
            for key, (_, _, is_sample) in list(self._cache.items()):
                if not is_sample:
                    del self._cache[key]
                    evicted = True
                    break
            if not evicted:
                break

    def get(self, image_id: str) -> tuple[str, np.ndarray, bool]:
        """Retrieve (filename, rgb_array_copy, is_sample) for an image_id."""
        self.ensure_samples()
        if image_id not in self._cache:
            raise ImageNotFoundError(
                f"Image '{image_id}' was not found or expired from cache. Please re-upload or select a sample."
            )
        filename, arr, is_sample = self._cache[image_id]
        if not is_sample:
            self._cache.move_to_end(image_id)
        return filename, arr.copy(), is_sample

    def list_samples(self) -> list[dict]:
        """Return all built-in sample descriptors with base64 previews."""
        self.ensure_samples()
        items = []
        for spec in SAMPLE_SPECS:
            _, arr, _ = self._cache[spec.id]
            h, w, c = arr.shape
            items.append(
                {
                    "id": spec.id,
                    "name": spec.name,
                    "category": spec.category,
                    "description": spec.description,
                    "width": w,
                    "height": h,
                    "channels": c,
                    "shape": [h, w, c],
                    "preview_base64": encode_png_data_uri(arr),
                }
            )
        return items


image_store = ImageStore()
