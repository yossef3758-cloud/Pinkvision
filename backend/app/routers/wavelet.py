"""Routes for Lab 8: Wavelet Transform (Haar & db5)."""

from fastapi import APIRouter, HTTPException
from ..processing.wavelet_ops import compute_haar_2x2, run_wavelet_lab
from ..schemas.wavelet import (
    Haar2x2Request,
    Haar2x2Response,
    WaveletRequest,
    WaveletResponse,
)
from ..utils.codegen import code_wavelet
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/wavelet", tags=["Lab 8: Wavelet Transform"])


@router.post("/process", response_model=WaveletResponse)
def wavelet_process(req: WaveletRequest) -> dict:
    """Run Haar or db5 2D DWT, detail thresholding, and IDWT reconstruction."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        res = run_wavelet_lab(
            rgb=rgb,
            wavelet=req.wavelet,
            level=req.level,
            threshold=req.threshold,
            view_mode=req.view_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "original_image": encode_png_data_uri(res["original_gray_rgb"]),
        "subbands_image": encode_png_data_uri(res["subbands_rgb"]),
        "reconstructed_image": encode_png_data_uri(res["reconstructed_rgb"]),
        "metrics": res["metrics"],
        "python_code": code_wavelet(
            req.wavelet, res["metrics"]["effective_level"], req.threshold
        ),
    }


@router.post("/haar2x2", response_model=Haar2x2Response)
def wavelet_haar_2x2(req: Haar2x2Request) -> dict:
    """Compute exact 2x2 Haar transform sub-bands cA, cH, cV, cD."""
    try:
        return compute_haar_2x2(req.matrix)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
