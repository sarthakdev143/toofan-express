"""Digital publishing endpoints (website, e-paper, social)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from toofan_shared.logging import get_logger

router = APIRouter()
log = get_logger(__name__)


class DigitalPublishRequest(BaseModel):
    edition_id: uuid.UUID
    targets: list[str]  # ["website", "epaper", "facebook", "twitter"]


class DigitalPublishResponse(BaseModel):
    edition_id: uuid.UUID
    results: dict[str, dict]


@router.post("/publish", response_model=DigitalPublishResponse)
async def publish_digital(payload: DigitalPublishRequest) -> DigitalPublishResponse:
    results: dict[str, dict] = {}
    for target in payload.targets:
        # In production: call target-specific webhooks / APIs
        log.info("digital.publish", target=target, edition=str(payload.edition_id))
        results[target] = {"status": "published", "url": f"https://{target}.patrika.com/{payload.edition_id}"}
    return DigitalPublishResponse(edition_id=payload.edition_id, results=results)
