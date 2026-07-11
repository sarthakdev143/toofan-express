"""Editorial palette endpoints."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.story import Story, StoryStatus
from toofan_shared.schemas.story import StoryOut, StoryUpdate
from app.services.scoring import ScoringService

router = APIRouter()
log = get_logger(__name__)


@router.get("/stories", response_model=list[StoryOut])
async def list_palette(
    category: str | None = None,
    min_score: int = Query(default=0, ge=0, le=100),
    limit: int = Query(default=50, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
) -> list[Story]:
    """List submitted stories sorted by score (descending)."""
    stmt = (
        select(Story)
        .where(Story.status == StoryStatus.SUBMITTED, Story.score >= min_score)
        .order_by(Story.score.desc(), Story.published_at.desc())
    )
    if category:
        stmt = stmt.where(Story.category == category.lower())
    stmt = stmt.limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())


@router.post("/stories/{story_id}/score", response_model=StoryOut)
async def rescore_story(
    story_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Story:
    story = await session.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    service = ScoringService()
    story.score = service.score(story)
    await session.flush()
    log.info("story.rescored", story_id=str(story.id), score=story.score)
    return story
