"""Routes for Lab 2: Digital Sound."""

from fastapi import APIRouter, Query, Response
from ..processing.sound_dsp import simulate_sound_pipeline, synthesize_audible_wav
from ..schemas.sound import SoundSimRequest, SoundSimResponse
from ..utils.codegen import code_sound

router = APIRouter(prefix="/labs/sound", tags=["Lab 2: Digital Sound"])


@router.post("/simulate", response_model=SoundSimResponse)
def simulate_sound(req: SoundSimRequest) -> dict:
    """Simulate continuous sine wave, gain, sampling, quantization, and ZOH DAC."""
    res = simulate_sound_pipeline(req.freq, req.fs, req.gain, req.bits)
    res["python_code"] = code_sound(req.freq, req.fs, req.gain, req.bits)
    return res


@router.get("/export-wav")
def export_sound_wav(
    freq: float = Query(default=5.0, ge=1.0, le=30.0),
    fs: float = Query(default=25.0, ge=4.0, le=80.0),
    gain: float = Query(default=1.0, ge=0.2, le=2.2),
    bits: int = Query(default=3, ge=1, le=8),
    mode: str = Query(default="quantized"),
) -> Response:
    """Synthesize and download audible 16-bit PCM WAV for the current sound settings."""
    wav_bytes = synthesize_audible_wav(freq, fs, gain, bits, mode=mode)
    return Response(
        content=wav_bytes,
        media_type="audio/wav",
        headers={"Content-Disposition": f'attachment; filename="pinkvision_{mode}.wav"'},
    )
