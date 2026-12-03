"""FastAPI integration tests covering health, upload, samples, and all 9 lab routers."""

from fastapi.testclient import TestClient


def test_health_and_samples(client: TestClient):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    s = client.get("/api/v1/samples")
    assert s.status_code == 200
    samples = s.json()
    assert len(samples) == 4
    assert samples[0]["id"] == "sample_flowers"


def test_upload_and_all_lab_endpoints(client: TestClient, sample_png_bytes: bytes):
    up = client.post(
        "/api/v1/images/upload",
        files={"file": ("test.png", sample_png_bytes, "image/png")},
    )
    assert up.status_code == 200
    image_id = up.json()["image_id"]

    # Lab 1: OOP
    assert client.post("/api/v1/labs/oop/inspect", json={"image_id": image_id, "x": 10, "y": 10}).status_code == 200
    assert client.post("/api/v1/labs/oop/pipeline", json={"image_id": image_id, "steps": [{"type": "invert"}]}).status_code == 200

    # Lab 2: Sound
    assert client.post("/api/v1/labs/sound/simulate", json={"freq": 5, "fs": 25, "gain": 1.0, "bits": 3}).status_code == 200
    assert client.get("/api/v1/labs/sound/export-wav?freq=5&fs=25&gain=1.0&bits=3").status_code == 200

    # Lab 3: Image Basics
    assert client.post("/api/v1/labs/image-basics/process", json={"image_id": image_id, "mode": "grayscale"}).status_code == 200

    # Lab 4: Histogram
    assert client.post("/api/v1/labs/histogram/analyze", json={"image_id": image_id, "mode": "both", "bins": 64, "mask_preset": "top_half"}).status_code == 200

    # Lab 5: Color Models
    assert client.post("/api/v1/labs/color-models/convert", json={"image_id": image_id, "mode": "cmyk"}).status_code == 200
    assert client.post("/api/v1/labs/color-models/pixel", json={"r": 225, "g": 29, "b": 116}).status_code == 200

    # Lab 6: Quantization
    assert client.post("/api/v1/labs/quantization/process", json={"image_id": image_id, "bits": 3, "view_mode": "all_depths"}).status_code == 200
    assert client.post("/api/v1/labs/quantization/array1d", json={"values": [0, 50, 100, 255]}).status_code == 200

    # Lab 7: DCT
    assert client.post("/api/v1/labs/dct/process", json={"image_id": image_id, "threshold": 10, "block_row": 1, "block_col": 1}).status_code == 200

    # Lab 8: Wavelet
    assert client.post("/api/v1/labs/wavelet/process", json={"image_id": image_id, "wavelet": "db5", "level": 1, "threshold": 0}).status_code == 200
    assert client.post("/api/v1/labs/wavelet/haar2x2", json={"matrix": [[1, 2], [3, 4]]}).status_code == 200

    # Lab 9: PinkVision 11 Classic Ops
    ops_resp = client.get("/api/v1/labs/pinkvision/operations")
    assert ops_resp.status_code == 200
    assert len(ops_resp.json()) == 11
    pv = client.post("/api/v1/labs/pinkvision/process", json={"image_id": image_id, "operation": "RGB to CMYK"})
    assert pv.status_code == 200


def test_validation_errors(client: TestClient):
    r404 = client.post("/api/v1/labs/pinkvision/process", json={"image_id": "missing", "operation": "RGB to CMY"})
    assert r404.status_code == 404

    r422 = client.post("/api/v1/labs/quantization/array1d", json={"values": []})
    assert r422.status_code == 422
