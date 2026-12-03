"""Application configuration constants for PinkVision Multimedia Studio."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent
SAMPLES_DIR = BASE_DIR / "samples"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

API_PREFIX = "/api/v1"
APP_TITLE = "PinkVision Multimedia Studio API"
APP_VERSION = "1.0.0"

MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB
MAX_CACHED_IMAGES = 32
ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "JPG", "WEBP", "BMP"}
