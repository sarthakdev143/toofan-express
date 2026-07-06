"""CMS-facing endpoints (proxied to Mock or Real client)."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from toofan_shared.logging import get_logger
from app.clients.factory import get_client
from app.transformers.cms import transform_cms_story, transform_placement_to_cms

router = APIRouter()
log = get_logger(__name__)


@router.get("/editions/{edition_date}/stories")
async def fetch_stories(edition_date: str) -> dict:
    client = get_client()
    raw_stories = await client.fetch_stories(edition_date)
    transformed = [transform_cms_story(s) for s in raw_stories]
    log.info("cms.stories.fetched", edition_date=edition_date, count=len(transformed))
    return {"status": "success", "data": transformed, "count": len(transformed)}


class PlacementPayload(BaseModel):
    edition_date: str
    page_number: int
    x: float
    y: float
    width: float
    height: float
    order: int = 1


@router.put("/stories/{story_id}/placement")
async def update_placement(story_id: str, payload: PlacementPayload) -> dict:
    client = get_client()
    cms_payload = transform_placement_to_cms(payload.model_dump())
    result = await client.update_story_placement(story_id, cms_payload)
    log.info("cms.placement.updated", story_id=story_id)
    return result
