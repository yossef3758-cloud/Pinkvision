"""Routes for Lab 4: Histogram & ROI Masking."""

from fastapi import APIRouter, HTTPException
from ..processing.histogram_ops import analyze_histogram
from ..schemas.histogram import HistogramRequest, HistogramResponse
from ..utils.codegen import code_histogram
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/histogram", tags=["Lab 4: Histogram"])


@router.post("/analyze", response_model=HistogramResponse)
def histogram_analyze(req: HistogramRequest) -> dict:
    """Compute masked Grayscale and RGB histograms with exact pixel count verification."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        res = analyze_histogram(
            rgb=rgb,
            mode=req.mode,
            bins=req.bins,
            mask_preset=req.mask_preset,
            custom_rect=req.custom_rect,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "original_image": encode_png_data_uri(rgb),
        "overlay_image": encode_png_data_uri(res["overlay"]),
        "hist_data": res["hist_data"],
        "metrics": res["metrics"],
        "resolved_rect": res["resolved_rect"],
        "python_code": code_histogram(req.mode, req.bins, res["resolved_rect"]),
    }
