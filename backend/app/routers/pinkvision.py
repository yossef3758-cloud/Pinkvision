"""Routes for the dedicated PinkVision 11-Operation Classic Studio."""

from fastapi import APIRouter, HTTPException
from ..processing.pinkvision_classic import (
    PINKVISION_OPERATION_CATALOG,
    run_pinkvision_operation,
)
from ..schemas.pinkvision import (
    PinkVisionOperationInfo,
    PinkVisionProcessRequest,
    PinkVisionProcessResponse,
)
from ..utils.codegen import code_pinkvision
from ..utils.image_io import encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(prefix="/labs/pinkvision", tags=["PinkVision Classic Studio"])


@router.get("/operations", response_model=list[PinkVisionOperationInfo])
def list_pinkvision_operations() -> list[dict]:
    """List all 11 preserved PinkVision notebook operations."""
    return PINKVISION_OPERATION_CATALOG


@router.post("/process", response_model=PinkVisionProcessResponse)
def process_pinkvision(req: PinkVisionProcessRequest) -> dict:
    """Execute one of the 11 preserved PinkVision operations on the active image."""
    try:
        _, rgb, _ = image_store.get(req.image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        processed, meta = run_pinkvision_operation(
            original_rgb=rgb,
            operation=req.operation,
            crop=req.crop,
            scale=req.scale,
            levels=req.levels,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    code = code_pinkvision(
        req.operation,
        {
            "crop": req.crop.model_dump(),
            "scale": req.scale,
            "levels": req.levels,
            "level": meta.get("level", 3),
        },
    )
    return {
        "operation": req.operation,
        "original_image": encode_png_data_uri(rgb),
        "processed_image": encode_png_data_uri(processed),
        "metadata": meta,
        "python_code": code,
    }
