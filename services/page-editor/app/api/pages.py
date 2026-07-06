"""Page CRUD endpoints (updated to emit finalise event)."""
from __future__ import annotations

import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.edition import Edition, EditionStatus
from toofan_shared.models.page import Page, PageStatus, PageComponent, ComponentType
from toofan_shared.models.story import Story
from toofan_shared.schemas.page import PageOut, PageComponentOut

router = APIRouter()
log = get_logger(__name__)


class CreateEditionRequest(BaseModel):
    city: str = Field(default="Jaipur")
    edition_date: date | None = None
    total_pages: int = Field(default=1, ge=1, le=100)


class CreatePageRequest(BaseModel):
    edition_id: uuid.UUID
    page_number: int = Field(default=1, ge=1)


class PlaceStoryRequest(BaseModel):
    story_id: uuid.UUID
    x: float = Field(ge=0)
    y: float = Field(ge=0)
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    z_index: int = 0


async def _get_page(session: AsyncSession, page_id: uuid.UUID) -> Page | None:
    stmt = select(Page).options(selectinload(Page.components)).where(Page.id == page_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


def _to_page_out(page: Page) -> PageOut:
    """Build PageOut without triggering lazy loads."""
    return PageOut(
        id=page.id,
        edition_id=page.edition_id,
        page_number=page.page_number,
        status=page.status,
        locked_by=page.locked_by,
        layout_snapshot=page.layout_snapshot,
        components=[
            PageComponentOut(
                id=c.id,
                component_type=c.component_type,
                ref_id=c.ref_id,
                x=c.x, y=c.y,
                width=c.width, height=c.height,
                z_index=c.z_index,
                style=c.style,
                is_locked=c.is_locked,
                manual_override=c.manual_override,
            )
            for c in (page.components or [])
        ],
        updated_at=page.updated_at,
    )


@router.post("/editions", status_code=201)
async def create_edition(
    payload: CreateEditionRequest,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Create a new edition for a city."""
    edition = Edition(
        edition_date=payload.edition_date or date.today(),
        city=payload.city,
        status=EditionStatus.PLANNED,
        total_pages=payload.total_pages,
    )
    session.add(edition)
    await session.flush()
    # Re-fetch
    edition = await session.get(Edition, edition.id)
    return {
        "id": str(edition.id),
        "edition_date": edition.edition_date.isoformat(),
        "city": edition.city,
        "status": edition.status.value,
        "total_pages": edition.total_pages,
    }


@router.get("/editions")
async def list_editions(session: AsyncSession = Depends(get_session)) -> list[dict]:
    result = await session.execute(select(Edition).order_by(Edition.created_at.desc()))
    return [
        {
            "id": str(e.id),
            "edition_date": e.edition_date.isoformat(),
            "city": e.city,
            "status": e.status.value,
            "total_pages": e.total_pages,
        }
        for e in result.scalars().all()
    ]


@router.post("/pages", response_model=PageOut, status_code=201)
async def create_page(
    payload: CreatePageRequest,
    session: AsyncSession = Depends(get_session),
) -> PageOut:
    """Create a new page in an edition."""
    page = Page(
        edition_id=payload.edition_id,
        page_number=payload.page_number,
        status=PageStatus.EMPTY,
    )
    session.add(page)
    await session.flush()
    page = await _get_page(session, page.id)
    return _to_page_out(page)


@router.post("/pages/{page_id}/stories", response_model=PageOut)
async def place_story_on_page(
    page_id: uuid.UUID,
    payload: PlaceStoryRequest,
    session: AsyncSession = Depends(get_session),
) -> PageOut:
    """Place a story as a component on a page."""
    page = await _get_page(session, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    story = await session.get(Story, payload.story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    comp = PageComponent(
        page_id=page_id,
        component_type=ComponentType.STORY,
        ref_id=story.id,
        x=payload.x, y=payload.y,
        width=payload.width, height=payload.height,
        z_index=payload.z_index,
        style={
            "font_family": "Times New Roman",
            "font_size": 10,
            "color": "cmyk(0,0,0,100)",
            "headline_font": "Helvetica",
            "headline_size": 24,
            "dpi": 300,
        },
    )
    session.add(comp)
    await session.flush()
    page = await _get_page(session, page_id)
    return _to_page_out(page)


@router.get("", response_model=list[PageOut])
async def list_pages(
    edition_id: uuid.UUID | None = None,
    status_filter: PageStatus | None = Query(default=None, alias="status"),
    session: AsyncSession = Depends(get_session),
) -> list[PageOut]:
    stmt = select(Page).options(selectinload(Page.components)).order_by(Page.page_number)
    if edition_id:
        stmt = stmt.where(Page.edition_id == edition_id)
    if status_filter:
        stmt = stmt.where(Page.status == status_filter)
    result = await session.execute(stmt)
    return [_to_page_out(p) for p in result.scalars().all()]


@router.get("/{page_id}", response_model=PageOut)
async def get_page(page_id: uuid.UUID, session: AsyncSession = Depends(get_session)) -> PageOut:
    page = await _get_page(session, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return _to_page_out(page)


@router.post("/{page_id}/finalise", response_model=PageOut)
async def finalise_page(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> PageOut:
    page = await _get_page(session, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    # Allow finalising from EMPTY, EDITED, or AUTO_LAITOUT states (dev flexibility)
    if page.status not in (PageStatus.EDITED, PageStatus.AUTO_LAITOUT, PageStatus.EMPTY):
        raise HTTPException(status_code=409, detail=f"Cannot finalise page in {page.status.value} state")
    page.status = PageStatus.FINALISED
    page.layout_snapshot = {
        "components": [
            {
                "id": str(c.id),
                "type": c.component_type.value,
                "x": c.x, "y": c.y, "w": c.width, "h": c.height,
            }
            for c in (page.components or [])
        ]
    }
    await session.flush()
    # Re-fetch to refresh updated_at
    page = await _get_page(session, page_id)

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PAGE_FINALISED,
        payload={
            "page_id": str(page.id),
            "story_count": sum(1 for c in (page.components or []) if c.component_type.value == "story"),
        },
        source="page-editor",
    ))
    log.info("page.finalised", page_id=str(page.id))
    return _to_page_out(page)
