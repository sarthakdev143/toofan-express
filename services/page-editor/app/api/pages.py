"""Page CRUD endpoints (updated to emit finalise event)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageStatus
from toofan_shared.schemas.page import PageOut

router = APIRouter()
log = get_logger(__name__)


@router.get("", response_model=list[PageOut])
async def list_pages(
    edition_id: uuid.UUID | None = None,
    status_filter: PageStatus | None = Query(default=None, alias="status"),
    session: AsyncSession = Depends(get_session),
) -> list[Page]:
    stmt = select(Page).options(selectinload(Page.components)).order_by(Page.page_number)
    if edition_id:
        stmt = stmt.where(Page.edition_id == edition_id)
    if status_filter:
        stmt = stmt.where(Page.status == status_filter)
    result = await session.execute(stmt)
    return list(result.scalars().all())


@router.get("/{page_id}", response_model=PageOut)
async def get_page(page_id: uuid.UUID, session: AsyncSession = Depends(get_session)) -> Page:
    stmt = select(Page).options(selectinload(Page.components)).where(Page.id == page_id)
    result = await session.execute(stmt)
    page = result.scalar_one_or_none()
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return page


@router.post("/{page_id}/finalise", response_model=PageOut)
async def finalise_page(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Page:
    stmt = select(Page).options(selectinload(Page.components)).where(Page.id == page_id)
    result = await session.execute(stmt)
    page = result.scalar_one_or_none()
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    if page.status not in (PageStatus.EDITED, PageStatus.AUTO_LAITOUT):
        raise HTTPException(status_code=409, detail=f"Cannot finalise page in {page.status.value} state")
    page.status = PageStatus.FINALISED
    page.layout_snapshot = {
        "components": [
            {
                "id": str(c.id),
                "type": c.component_type.value,
                "x": c.x, "y": c.y, "w": c.width, "h": c.height,
            }
            for c in page.components
        ]
    }
    await session.flush()

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PAGE_FINALISED,
        payload={
            "page_id": str(page.id),
            "story_count": sum(1 for c in page.components if c.component_type.value == "story"),
        },
        source="page-editor",
    ))
    log.info("page.finalised", page_id=str(page.id))
    return page
