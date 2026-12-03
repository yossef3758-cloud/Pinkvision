"""Unit tests for Labs 1-8 processing algorithms."""

import numpy as np
from app.processing.color_models import calculate_single_pixel, convert_color_models
from app.processing.dct_ops import run_dct_compression
from app.processing.histogram_ops import analyze_histogram
from app.processing.image_basics import process_image_basics
from app.processing.oop_filters import inspect_pixel, run_oop_pipeline
from app.processing.quantization import quantize_1d_array, run_image_quantization
from app.processing.sound_dsp import simulate_sound_pipeline, synthesize_audible_wav
from app.processing.wavelet_ops import compute_haar_2x2, run_wavelet_lab
from app.schemas.common import CropRect


def test_oop_inspect_and_pipeline(sample_rgb: np.ndarray):
    info = inspect_pixel(sample_rgb, x=5, y=3)
    assert info["rgb"] == [int(v) for v in sample_rgb[3, 5]]
    assert info["bgr"] == info["rgb"][::-1]

    out, trace = run_oop_pipeline(
        sample_rgb,
        [{"type": "grayscale"}, {"type": "threshold", "params": {"threshold": 100}}],
    )
    assert trace[0]["class_name"] == "GrayscaleFilter"
    assert trace[0]["shape"] == [64, 96]
    assert out.shape == (64, 96)


def test_sound_nyquist_and_aliasing():
    ok = simulate_sound_pipeline(freq=5, fs=25, gain=1.0, bits=3)
    assert ok["is_aliasing"] is False
    assert ok["nyquist_min"] == 10.0

    aliased = simulate_sound_pipeline(freq=12, fs=15, gain=1.0, bits=3)
    assert aliased["is_aliasing"] is True
    assert aliased["apparent_freq"] == 3.0

    wav_bytes = synthesize_audible_wav(5, 25, 1.0, 3, mode="quantized")
    assert wav_bytes[:4] == b"RIFF"


def test_image_basics_modes(sample_rgb: np.ndarray):
    out_rot, info = process_image_basics(
        sample_rgb, "rotate", 127, 50, 90, CropRect(x1=0, y1=0, x2=10, y2=10)
    )
    assert out_rot.shape == (96, 64, 3)
    assert info["output_shape"] == [96, 64, 3]


def test_histogram_conservation(sample_rgb: np.ndarray):
    res = analyze_histogram(
        sample_rgb, "both", 32, "center", CropRect(x1=0, y1=0, x2=10, y2=10)
    )
    assert res["metrics"]["conservation_ok"] is True
    assert res["metrics"]["hist_sum"] == res["metrics"]["masked_pixels"]


def test_color_models_lossless_cmyk_and_black_pixel(sample_rgb: np.ndarray):
    res = convert_color_models(sample_rgb, "reconstruct_cmyk", "tinted")
    assert res["metrics"]["max_recon_error"] <= 1

    black = calculate_single_pixel(0, 0, 0)
    assert black["cmyk"] == {"c": 0.0, "m": 0.0, "y": 0.0, "k": 100.0}


def test_quantization_and_1d():
    arr = np.arange(0, 256, dtype=np.uint8).reshape(16, 16, 1)
    rgb = np.repeat(arr, 3, axis=2)
    res8 = run_image_quantization(rgb, 8, "comparison")
    assert res8["metrics"]["mse"] == 0.0
    assert res8["metrics"]["psnr_db"] is None

    res1d = quantize_1d_array([0, 50, 100, 150, 200, 255])
    assert len(res1d["bit_3"]) == 6


def test_dct_lossless_at_zero(sample_rgb: np.ndarray):
    res = run_dct_compression(sample_rgb, threshold=0.0, block_row=2, block_col=3)
    assert res["metrics"]["mse"] < 1.0
    assert len(res["block_data"]["dct_8x8"]) == 8


def test_wavelet_haar_2x2_and_db5(sample_rgb: np.ndarray):
    res = run_wavelet_lab(sample_rgb, wavelet="haar", level=2, threshold=0.0, view_mode="pyramid")
    assert res["metrics"]["mse"] < 1e-4

    h2 = compute_haar_2x2([[9, 9], [0, 0]])
    assert h2["cA"] == 9.0
    assert h2["cH"] == 9.0
    assert h2["cV"] == 0.0
