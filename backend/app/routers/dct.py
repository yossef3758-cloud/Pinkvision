"""Routes for Lab 7: 8x8 DCT & IDCT Compression."""

from fastapi import APIRouter, HTTPException
from ..processing.dct_ops import run_dct_compression
from ..schemas.dct import DctRequest, DctResponse
from ..utils.codegen import code_dct
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/dct", tags=["Lab 7: DCT & IDCT"])


@router.post("/process", response_model=DctResponse)
def dct_process(req: DctRequest) -> dict:
    """Compute 8x8 block DCT, threshold spectrum, IDCT reconstruction, and block matrix."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        res = run_dct_compression(rgb, req.threshold, req.block_row, req.block_col)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    bd = res["block_data"]
    return {
        "original_aligned": encode_png_data_uri(res["aligned_rgb"]),
        "spectrum_image": encode_png_data_uri(res["spectrum_rgb"]),
        "reconstructed_image": encode_png_data_uri(res["reconstructed_rgb"]),
        "block_data": bd,
        "metrics": res["metrics"],
        "python_code": code_dct(req.threshold, bd["row"], bd["col"]),
    }
