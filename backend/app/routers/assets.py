"""Asset routes: sample presets, image upload, and raw image retrieval."""

from fastapi import APIRouter, File, HTTPException, Response, UploadFile
from ..schemas.common import SampleInfo, UploadImageResponse
from ..utils.image_io import ImageValidationError, decode_upload_bytes, encode_png_bytes, encode_png_data_uri
from ..utils.image_store import ImageNotFoundError, image_store

router = APIRouter(tags=["Assets"])


@router.get("/samples", response_model=list[SampleInfo])
def get_samples() -> list[dict]:
    """Return built-in sample image presets."""
    return image_store.list_samples()


@router.post("/images/upload", response_model=UploadImageResponse)
async def upload_image(file: UploadFile = File(...)) -> dict:
    """Decode, validate, and cache an uploaded image, returning an image_id."""
    try:
        raw = await file.read()
        rgb = decode_upload_bytes(raw)
    except ImageValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    filename = file.filename or "uploaded_image.png"
    image_id = image_store.put_uploaded(filename, rgb)
    h, w, c = rgb.shape
    return {
        "image_id": image_id,
        "filename": filename,
        "width": int(w),
        "height": int(h),
        "channels": int(c),
        "shape": [int(h), int(w), int(c)],
        "is_sample": False,
        "preview_base64": encode_png_data_uri(rgb),
    }


@router.get("/images/{image_id}/original")
def get_original_image(image_id: str) -> Response:
    """Stream the cached original image as PNG."""
    try:
        _, rgb, _ = image_store.get(image_id)
    except ImageNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(content=encode_png_bytes(rgb), media_type="image/png")
