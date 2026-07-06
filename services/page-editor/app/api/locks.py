"""Page locking endpoints (Redis-backed distributed lock)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from toofan_shared.logging import get_logger
from toofan_shared.redis_client import (
    acquire_page_lock,
    release_page_lock,
    renew_page_lock,
    PageLockAcquisitionError,
)

router = APIRouter()
log = get_logger(__name__)


class LockRequest(BaseModel):
    editor_id: str


class LockResponse(BaseModel):
    page_id: uuid.UUID
    editor_id: str
    token: str
    ttl_seconds: int = 300


@router.post("", response_model=LockResponse)
async def acquire_lock(page_id: uuid.UUID, payload: LockRequest) -> LockResponse:
    try:
        token = await acquire_page_lock(str(page_id), payload.editor_id)
        log.info("lock.acquired", page_id=str(page_id), editor=payload.editor_id)
        return LockResponse(page_id=page_id, editor_id=payload.editor_id, token=token)
    except PageLockAcquisitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/renew", response_model=dict)
async def renew_lock(
    page_id: uuid.UUID,
    payload: LockRequest,
    token: str,
) -> dict:
    renewed = await renew_page_lock(str(page_id), payload.editor_id, token)
    if not renewed:
        raise HTTPException(status_code=409, detail="Lock lost")
    return {"status": "renewed"}


@router.delete("", response_model=dict)
async def release_lock(
    page_id: uuid.UUID,
    payload: LockRequest,
    token: str,
) -> dict:
    released = await release_page_lock(str(page_id), payload.editor_id, token)
    if not released:
        raise HTTPException(status_code=409, detail="Lock not held by this editor")
    log.info("lock.released", page_id=str(page_id), editor=payload.editor_id)
    return {"status": "released"}
