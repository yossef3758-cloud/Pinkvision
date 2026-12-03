"""Routes for Lab 3: Digital Image Processing."""

from fastapi import APIRouter, HTTPException
from ..processing.image_basics import process_image_basics
from ..schemas.image_basics import ImageBasicsRequest, ImageBasicsResponse
from ..utils.codegen import code_image_basics
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/image-basics", tags=["Lab 3: Digital Image Processing"])


@router.post("/process", response_model=ImageBasicsResponse)
def image_basics_process(req: ImageBasicsRequest) -> dict:
    """Apply Grayscale, Binary Threshold, Crop, Resize, Rotate, or BGR Trap."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        out, info = process_image_basics(
            rgb=rgb,
            mode=req.mode,
            threshold=req.threshold,
            scale_pct=req.scale_pct,
            angle=req.angle,
            crop=req.crop,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    out_h, out_w = info["output_shape"][0], info["output_shape"][1]
    return {
        "mode": req.mode,
        "original_image": encode_png_data_uri(rgb),
        "processed_image": encode_png_data_uri(out),
        "input_shape": info["input_shape"],
        "output_shape": info["output_shape"],
        "metrics": info["metrics"],
        "python_code": code_image_basics(
            req.mode,
            {
                "threshold": req.threshold,
                "scale_pct": req.scale_pct,
                "angle": req.angle,
                "crop": req.crop.model_dump(),
            },
            out_w=out_w,
            out_h=out_h,
        ),
    }
