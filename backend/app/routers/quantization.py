"""Routes for Lab 6: Image Quantization."""

from fastapi import APIRouter, HTTPException
from ..processing.quantization import quantize_1d_array, run_image_quantization
from ..schemas.quantization import (
    Array1DRequest,
    Array1DResponse,
    QuantizeRequest,
    QuantizeResponse,
)
from ..utils.codegen import code_quantization
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/quantization", tags=["Lab 6: Quantization"])


@router.post("/process", response_model=QuantizeResponse)
def quantization_process(req: QuantizeRequest) -> dict:
    """Quantize image at 1..8 bits per channel and compute MSE & PSNR."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    res = run_image_quantization(rgb, req.bits, req.view_mode)
    depth_grid = [
        {
            "bits": item["bits"],
            "levels": item["levels"],
            "mse": item["mse"],
            "psnr_db": item["psnr_db"],
            "image": encode_png_data_uri(item["array"]),
        }
        for item in res["depth_grid"]
    ]
    return {
        "original_image": encode_png_data_uri(rgb),
        "processed_image": encode_png_data_uri(res["processed"]),
        "depth_grid": depth_grid,
        "metrics": res["metrics"],
        "python_code": code_quantization(req.bits),
    }


@router.post("/array1d", response_model=Array1DResponse)
def quantization_array_1d(req: Array1DRequest) -> dict:
    """Quantize a 1D numeric array at 3-bit, 2-bit, and 1-bit levels."""
    return quantize_1d_array(req.values)
