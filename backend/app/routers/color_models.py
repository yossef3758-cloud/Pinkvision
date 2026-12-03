"""Routes for Lab 5: Color Models (CMY, CMYK, HSV)."""

from fastapi import APIRouter, HTTPException
from ..processing.color_models import calculate_single_pixel, convert_color_models
from ..schemas.color_models import (
    ColorModelRequest,
    ColorModelResponse,
    PixelCalcRequest,
    PixelCalcResponse,
)
from ..utils.codegen import code_color_models
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/color-models", tags=["Lab 5: Color Models"])


@router.post("/convert", response_model=ColorModelResponse)
def color_models_convert(req: ColorModelRequest) -> dict:
    """Convert image into CMY, CMYK, reconstructed CMYK->RGB, or HSV channels."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    res = convert_color_models(rgb, req.mode, req.plate_style)
    plates = [
        {"label": p["label"], "image": encode_png_data_uri(p["array"])}
        for p in res["plates"]
    ]
    return {
        "mode": req.mode,
        "original_image": encode_png_data_uri(rgb),
        "main_image": encode_png_data_uri(res["main_image"]),
        "plates": plates,
        "metrics": res["metrics"],
        "python_code": code_color_models(req.mode),
    }


@router.post("/pixel", response_model=PixelCalcResponse)
def color_models_pixel(req: PixelCalcRequest) -> dict:
    """Compute exact CMY, CMYK, HSV, and Hex values for a single RGB pixel."""
    return calculate_single_pixel(req.r, req.g, req.b)
