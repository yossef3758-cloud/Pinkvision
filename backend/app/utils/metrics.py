"""Quantitative image and signal quality metrics."""

import math
import numpy as np


def compute_mse(reference: np.ndarray, target: np.ndarray) -> float:
    """Compute Mean Squared Error between two identically shaped arrays."""
    ref_f = reference.astype(np.float64)
    tgt_f = target.astype(np.float64)
    return float(np.mean((ref_f - tgt_f) ** 2))


def compute_psnr(reference: np.ndarray, target: np.ndarray, max_val: float = 255.0) -> float | None:
    """Compute Peak Signal-to-Noise Ratio in dB; returns None when MSE is ~0 (exact match)."""
    mse = compute_mse(reference, target)
    if mse <= 1e-12:
        return None
    return float(10.0 * math.log10((max_val ** 2) / mse))


def compute_sqnr_db(reference: np.ndarray, quantized: np.ndarray) -> float | None:
    """Compute Signal-to-Quantization-Noise Ratio in dB."""
    noise_power = float(np.mean((reference.astype(np.float64) - quantized.astype(np.float64)) ** 2))
    if noise_power <= 1e-12:
        return None
    signal_power = float(np.mean(reference.astype(np.float64) ** 2))
    if signal_power <= 1e-12:
        return 0.0
    return float(10.0 * math.log10(signal_power / noise_power))
