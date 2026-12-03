"""Routes for Lab 1: Python & OOP."""

from fastapi import APIRouter, HTTPException
from ..processing.oop_filters import inspect_pixel, run_oop_pipeline
from ..schemas.oop import (
    PipelineRequest,
    PipelineResponse,
    PixelInspectRequest,
    PixelInspectResponse,
)
from ..utils.codegen import code_oop_inspect, code_oop_pipeline
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/oop", tags=["Lab 1: Python & OOP"])


@router.post("/inspect", response_model=PixelInspectResponse)
def oop_inspect_pixel(req: PixelInspectRequest) -> dict:
    """Inspect NumPy array shape, dtype, RGB, and OpenCV BGR at [y, x]."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    info = inspect_pixel(rgb, req.x, req.y)
    info["python_code"] = code_oop_inspect(
        info["shape"], info["coords"][1], info["coords"][0], info["rgb"], info["bgr"]
    )
    return info


@router.post("/pipeline", response_model=PipelineResponse)
def oop_run_pipeline(req: PipelineRequest) -> dict:
    """Execute sequential ImageFilter subclass pipeline."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    steps_dicts = [s.model_dump() for s in req.steps]
    try:
        processed, trace = run_oop_pipeline(rgb, steps_dicts)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "original_image": encode_png_data_uri(rgb),
        "processed_image": encode_png_data_uri(processed),
        "trace": trace,
        "python_code": code_oop_pipeline(steps_dicts),
    }
