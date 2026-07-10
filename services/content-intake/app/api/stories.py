"""Story CRUD endpoints for the Content Intake service."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.story import Story, StoryImage, StoryStatus
from toofan_shared.schemas.story import StoryCreate, StoryOut, StoryUpdate

router = APIRouter()
log = get_logger(__name__)


@router.post("", response_model=StoryOut, status_code=status.HTTP_201_CREATED)
async def create_story(
    payload: StoryCreate,
    session: AsyncSession = Depends(get_session),
) -> Story:
    """Submit a new story (reporter-facing)."""
    word_count = len(payload.content.split())
    story = Story(
        headline=payload.headline,
        byline=payload.byline,
        content=payload.content,
        summary=payload.summary,
        category=payload.category.lower(),
        priority=payload.priority,
        external_id=payload.external_id,
        deck_type=payload.deck_type,
        preferred_page=payload.preferred_page,
        word_count=word_count,
        status=StoryStatus.DRAFT,
    )
    for img in payload.images:
        story.images.append(
            StoryImage(
                image_id=img.image_id,
                url=img.url,
                caption=img.caption,
                width=img.width,
                height=img.height,
                is_primary=img.is_primary,
                s3_key=img.url.split("/")[-1] if img.url else "",
            )
        )
    session.add(story)
    await session.flush()
    log.info("story.created", story_id=str(story.id), headline=story.headline)
    return story


@router.get("", response_model=list[StoryOut])
async def list_stories(
    status_filter: StoryStatus | None = Query(default=None, alias="status"),
    category: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
) -> list[Story]:
    stmt = select(Story).order_by(Story.created_at.desc())
    if status_filter:
        stmt = stmt.where(Story.status == status_filter)
    if category:
        stmt = stmt.where(Story.category == category.lower())
    stmt = stmt.limit(limit).offset(offset)
    result = await session.execute(stmt)
    return list(result.scalars().all())


@router.get("/{story_id}", response_model=StoryOut)
async def get_story(story_id: uuid.UUID, session: AsyncSession = Depends(get_session)) -> Story:
    story = await session.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    return story


@router.patch("/{story_id}", response_model=StoryOut)
async def update_story(
    story_id: uuid.UUID,
    payload: StoryUpdate,
    session: AsyncSession = Depends(get_session),
) -> Story:
    story = await session.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    update_data = payload.model_dump(exclude_unset=True)
    if "content" in update_data:
        update_data["word_count"] = len(update_data["content"].split())
    for k, v in update_data.items():
        setattr(story, k, v)
    await session.flush()
    log.info("story.updated", story_id=str(story.id))
    return story


@router.post("/{story_id}/submit", response_model=StoryOut)
async def submit_story(
    story_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> Story:
    story = await session.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    if story.status != StoryStatus.DRAFT:
        raise HTTPException(status_code=409, detail=f"Story is in {story.status.value} state")
    story.status = StoryStatus.SUBMITTED
    story.published_at = datetime.now(timezone.utc)
    await session.flush()

    # Emit event for downstream services (Editorial Palette, Agent Orchestrator)
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.STORY_SUBMITTED,
        payload={"story_id": str(story.id), "category": story.category, "priority": story.priority.value},
        source="content-intake",
    ))
    log.info("story.submitted", story_id=str(story.id), topic=Topics.STORY_SUBMITTED)
    return story
