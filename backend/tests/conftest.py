"""Shared pytest fixtures for PinkVision backend tests."""

import io
import numpy as np
from PIL import Image
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(scope="session")
def client() -> TestClient:
    app = create_app()
    with TestClient(app) as tc:
        yield tc


@pytest.fixture()
def sample_rgb() -> np.ndarray:
    """Deterministic 64x96 RGB gradient + edges test image."""
    y, x = np.mgrid[0:64, 0:96]
    r = ((x / 95.0) * 255).astype(np.uint8)
    g = ((y / 63.0) * 255).astype(np.uint8)
    b = (((x + y) / 158.0) * 255).astype(np.uint8)
    return np.stack([r, g, b], axis=-1)


@pytest.fixture()
def sample_png_bytes(sample_rgb: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(sample_rgb).save(buf, format="PNG")
    return buf.getvalue()
