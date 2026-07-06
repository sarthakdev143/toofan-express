"""Editorial palette endpoints."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.story import Story, StoryStatus
from toofan_shared.schemas.story import StoryOut
from app.services.scoring import ScoringService

router = APIRouter()
log = get_logger(__name__)


class AssignRequest(BaseModel):
    page_id: uuid.UUID
    deck_type: str | None = None
    preferred_page: int | None = Field(default=None, ge=1)


@router.get("/stories", response_model=list[StoryOut])
async def list_palette(
    category: str | None = None,
    min_score: int = Query(default=0, ge=0, le=100),
    limit: int = Query(default=50, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
) -> list[StoryOut]:
    stmt = (
        select(Story)
        .options(selectinload(Story.images))
        .where(Story.status == StoryStatus.SUBMITTED, Story.score >= min_score)
        .order_by(Story.score.desc(), Story.published_at.desc())
    )
    if category:
        stmt = stmt.where(Story.category == category.lower())
    stmt = stmt.limit(limit)
    result = await session.execute(stmt)
    return [StoryOut.model_validate(s) for s in result.scalars().all()]


@router.post("/stories/{story_id}/score", response_model=StoryOut)
async def rescore_story(
    story_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> StoryOut:
    stmt = select(Story).options(selectinload(Story.images)).where(Story.id == story_id)
    story = (await session.execute(stmt)).scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    service = ScoringService()
    story.score = service.score(story)
    await session.flush()
    # Re-fetch to refresh updated_at
    story = (await session.execute(
        select(Story).options(selectinload(Story.images)).where(Story.id == story_id)
    )).scalar_one()
    log.info("story.rescored", story_id=str(story.id), score=story.score)
    return StoryOut.model_validate(story)


@router.post("/stories/{story_id}/assign", response_model=StoryOut)
async def assign_story_to_page(
    story_id: uuid.UUID,
    payload: AssignRequest,
    session: AsyncSession = Depends(get_session),
) -> StoryOut:
    """Mark a story as assigned to a specific page (triggers layout request)."""
    stmt = select(Story).options(selectinload(Story.images)).where(Story.id == story_id)
    story = (await session.execute(stmt)).scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    if story.status != StoryStatus.SUBMITTED:
        raise HTTPException(status_code=409, detail=f"Story is in {story.status.value} state")
    story.status = StoryStatus.APPROVED
    story.preferred_page = payload.preferred_page or story.preferred_page
    await session.flush()

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.STORY_ASSIGNED,
        payload={
            "story_id": str(story.id),
            "page_id": str(payload.page_id),
            "deck_type": payload.deck_type or (story.deck_type.value if story.deck_type else None),
        },
        source="editorial-palette",
    ))
    log.info("story.assigned", story_id=str(story.id), page_id=str(payload.page_id))
    story = (await session.execute(
        select(Story).options(selectinload(Story.images)).where(Story.id == story_id)
    )).scalar_one()
    return StoryOut.model_validate(story)
