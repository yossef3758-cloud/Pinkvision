"""Lab 2: Digital Sound synthesis, Nyquist/aliasing, quantization, and DAC ZOH."""

import io
import wave
from typing import Any, Dict
import numpy as np

from ..utils.metrics import compute_mse, compute_sqnr_db


def simulate_sound_pipeline(
    freq: float, fs: float, gain: float, bits: int
) -> Dict[str, Any]:
    """Simulate 1-second analog sine -> gain -> sampling -> quantization -> ZOH DAC."""
    duration = 1.0
    analog_n = 600
    t_analog = np.linspace(0.0, duration, analog_n, endpoint=False)
    y_raw = gain * np.sin(2.0 * np.pi * freq * t_analog)
    clipping_detected = bool(np.max(np.abs(y_raw)) > 1.0 + 1e-9)
    y_analog = np.clip(y_raw, -1.0, 1.0)

    # Discrete sampling at Fs
    t_sampled = np.arange(0.0, duration, 1.0 / fs)
    y_sampled_raw = gain * np.sin(2.0 * np.pi * freq * t_sampled)
    y_sampled = np.clip(y_sampled_raw, -1.0, 1.0)

    # Uniform bipolar quantization across [-1.0, 1.0] into 2^bits levels
    levels = 2 ** int(bits)
    quant_levels = np.linspace(-1.0, 1.0, levels)
    normalized = (y_sampled + 1.0) / 2.0
    q_idx = np.round(normalized * (levels - 1))
    y_quantized = (q_idx / max(1, levels - 1)) * 2.0 - 1.0

    # Zero-Order Hold (DAC) staircase points across [0, duration]
    t_dac: list[float] = []
    y_dac: list[float] = []
    dt = 1.0 / fs
    for i, ts in enumerate(t_sampled):
        t_next = min(duration, float(ts + dt))
        val = float(y_quantized[i])
        t_dac.append(round(float(ts), 5))
        y_dac.append(round(val, 5))
        t_dac.append(round(t_next, 5))
        y_dac.append(round(val, 5))

    nyquist_min = 2.0 * freq
    is_aliasing = bool(fs <= nyquist_min)
    # Folded apparent frequency in [0, fs/2]
    k = round(freq / fs)
    apparent_freq = abs(freq - k * fs)

    mse = compute_mse(y_sampled, y_quantized)
    sqnr_db = compute_sqnr_db(y_sampled, y_quantized)

    return {
        "freq": float(freq),
        "fs": float(fs),
        "gain": float(gain),
        "bits": int(bits),
        "levels": int(levels),
        "nyquist_min": round(float(nyquist_min), 2),
        "is_aliasing": is_aliasing,
        "apparent_freq": round(float(apparent_freq), 2),
        "clipping_detected": clipping_detected,
        "mse": round(float(mse), 6),
        "sqnr_db": None if sqnr_db is None else round(float(sqnr_db), 2),
        "series": {
            "t_analog": [round(float(v), 5) for v in t_analog],
            "y_analog": [round(float(v), 5) for v in y_analog],
            "t_sampled": [round(float(v), 5) for v in t_sampled],
            "y_sampled": [round(float(v), 5) for v in y_sampled],
            "y_quantized": [round(float(v), 5) for v in y_quantized],
            "t_dac": t_dac,
            "y_dac": y_dac,
            "quant_levels": [round(float(v), 5) for v in quant_levels],
        },
    }


def synthesize_audible_wav(
    freq: float, fs: float, gain: float, bits: int, mode: str = "quantized"
) -> bytes:
    """Render an audible 1.5s 16-bit PCM WAV (scaled x60 Hz into audible range)."""
    audio_sr = 22050
    duration = 1.5
    audible_mult = 60.0
    n_samples = int(audio_sr * duration)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    if mode == "original":
        sig = np.clip(gain * np.sin(2.0 * np.pi * (freq * audible_mult) * t), -1.0, 1.0)
    else:
        # Sample at Fs*60 then hold + quantize to reflect aliasing & bit reduction audibly
        effective_fs = fs * audible_mult
        step_samples = max(1, int(round(audio_sr / effective_fs)))
        sample_idx = (np.arange(n_samples) // step_samples) * step_samples
        t_held = t[sample_idx]
        held = np.clip(gain * np.sin(2.0 * np.pi * (freq * audible_mult) * t_held), -1.0, 1.0)
        levels = 2 ** int(bits)
        q_idx = np.round(((held + 1.0) / 2.0) * (levels - 1))
        sig = (q_idx / max(1, levels - 1)) * 2.0 - 1.0

    pcm = (sig * 32767.0 * 0.7).clip(-32767, 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(audio_sr)
        wf.writeframes(pcm.tobytes())
    return buf.getvalue()
