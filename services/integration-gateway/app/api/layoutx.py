"""LayOutX-facing endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from toofan_shared.logging import get_logger
from app.clients.factory import get_client
from app.transformers.layoutx import transform_layoutx_ad

router = APIRouter()
log = get_logger(__name__)


@router.get("/editions/{edition_date}/ads")
async def fetch_ads(edition_date: str) -> dict:
    client = get_client()
    raw_ads = await client.fetch_ads(edition_date)
    transformed = [transform_layoutx_ad(a) for a in raw_ads]
    log.info("layoutx.ads.fetched", edition_date=edition_date, count=len(transformed))
    return {"status": "success", "data": transformed, "count": len(transformed)}
