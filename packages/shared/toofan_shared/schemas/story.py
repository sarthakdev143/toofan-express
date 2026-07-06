"""Pydantic schemas for Story endpoints (request/response DTOs)."""
from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from toofan_shared.models.story import Priority, StoryStatus, DeckType


class StoryImageIn(BaseModel):
    image_id: str | None = None
    url: str
    caption: str | None = None
    width: int | None = None
    height: int | None = None
    is_primary: bool = False


class StoryImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    image_id: str | None
    s3_key: str
    url: str | None
    caption: str | None
    width: int | None
    height: int | None
    is_primary: bool


class StoryCreate(BaseModel):
    headline: str = Field(min_length=3, max_length=255)
    byline: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1)
    summary: str | None = None
    category: str = Field(min_length=1, max_length=64)
    priority: Priority = Priority.STANDARD
    external_id: str | None = None
    deck_type: DeckType | None = None
    preferred_page: int | None = Field(default=None, ge=1)
    images: list[StoryImageIn] = Field(default_factory=list)


class StoryUpdate(BaseModel):
    headline: str | None = Field(default=None, min_length=3, max_length=255)
    content: str | None = None
    summary: str | None = None
    category: str | None = None
    priority: Priority | None = None
    status: StoryStatus | None = None
    score: int | None = Field(default=None, ge=0, le=100)


class StoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    external_id: str | None
    headline: str
    byline: str
    content: str
    summary: str | None
    category: str
    status: StoryStatus
    priority: Priority
    word_count: int
    score: int
    deck_type: DeckType | None
    preferred_page: int | None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    images: list[StoryImageOut] = Field(default_factory=list)
