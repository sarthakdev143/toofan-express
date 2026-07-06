"""Image upload endpoint."""
from __future__ import annotations

import io

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse
from PIL import Image

from app.services.storage import get_storage
from toofan_shared.logging import get_logger

router = APIRouter()
log = get_logger(__name__)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_image(file: UploadFile = File(...)) -> JSONResponse:
    if file.content_type not in ALLOWED_TYPES:
        return JSONResponse(
            status_code=415,
            content={"error": f"Unsupported type {file.content_type}. Allowed: {ALLOWED_TYPES}"},
        )
    data = await file.read()
    if len(data) > MAX_SIZE_BYTES:
        return JSONResponse(status_code=413, content={"error": "File too large"})

    # Extract dimensions
    img = Image.open(io.BytesIO(data))
    width, height = img.size

    storage = get_storage()
    await storage.ensure_bucket()
    ext = ".jpg" if file.content_type == "image/jpeg" else "." + file.content_type.split("/")[-1]
    key, _ = await storage.upload_image(io.BytesIO(data), ext=ext)
    url = await storage.presigned_url(key)

    log.info("image.uploaded", key=key, width=width, height=height, bytes=len(data))
    return JSONResponse(
        status_code=201,
        content={"s3_key": key, "url": url, "width": width, "height": height},
    )
