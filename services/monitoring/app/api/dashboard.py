"""Dashboard endpoints - aggregated stats for the production dashboard."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone, timedelta
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.edition import Edition, EditionStatus
from toofan_shared.models.page import Page, PageStatus
from toofan_shared.models.story import Story, StoryStatus

router = APIRouter()
log = get_logger(__name__)


@router.get("/overview")
async def overview(session: AsyncSession = Depends(get_session)) -> dict:
    """Top-level dashboard overview."""
    today = datetime.now(timezone.utc).date()

    editions_today = await session.scalar(
        select(func.count(Edition.id)).where(Edition.edition_date == today)
    )
    pages_finalised = await session.scalar(
        select(func.count(Page.id)).where(Page.status == PageStatus.FINALISED)
    )
    pages_exported = await session.scalar(
        select(func.count(Page.id)).where(Page.status == PageStatus.EXPORTED)
    )
    stories_submitted = await session.scalar(
        select(func.count(Story.id)).where(Story.status == StoryStatus.SUBMITTED)
    )
    stories_pending = await session.scalar(
        select(func.count(Story.id)).where(Story.status == StoryStatus.DRAFT)
    )

    return {
        "date": today.isoformat(),
        "editions_today": editions_today or 0,
        "pages_finalised": pages_finalised or 0,
        "pages_exported": pages_exported or 0,
        "stories_submitted": stories_submitted or 0,
        "stories_pending_review": stories_pending or 0,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/editions/{edition_id}")
async def edition_detail(
    edition_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Per-edition breakdown: pages, stories, status distribution."""
    edition = await session.get(Edition, edition_id)
    if not edition:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Edition not found")

    page_status_counts = await session.execute(
        select(Page.status, func.count(Page.id))
        .where(Page.edition_id == edition_id)
        .group_by(Page.status)
    )
    status_dist = {row[0].value: row[1] for row in page_status_counts}

    return {
        "edition_id": str(edition.id),
        "edition_date": edition.edition_date.isoformat(),
        "city": edition.city,
        "status": edition.status.value,
        "total_pages": edition.total_pages,
        "page_status_distribution": status_dist,
    }


@router.get("/bottlenecks")
async def bottlenecks(session: AsyncSession = Depends(get_session)) -> dict:
    """Identify production bottlenecks (pages stuck in non-final states)."""
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
    stmt = (
        select(Page)
        .where(Page.updated_at < cutoff)
        .where(Page.status.not_in([PageStatus.FINALISED, PageStatus.EXPORTED, PageStatus.LOCKED]))
    )
    result = await session.execute(stmt)
    stuck_pages = [
        {
            "page_id": str(p.id),
            "page_number": p.page_number,
            "status": p.status.value,
            "updated_at": p.updated_at.isoformat(),
        }
        for p in result.scalars().all()
    ]

    return {
        "stuck_pages_count": len(stuck_pages),
        "stuck_pages": stuck_pages[:20],
        "threshold_minutes": 30,
    }
