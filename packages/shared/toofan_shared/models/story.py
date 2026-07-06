"""Story and StoryImage ORM models.

A story is the atomic unit of editorial content. It originates from either
the reporter dashboard (M1) or the CMS (M9). Each story can have multiple
images, exactly one of which is marked `is_primary`.
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from toofan_shared.db import Base
from toofan_shared.models._mixins import PortableUUID, UUIDPKMixin, TimestampMixin


class StoryStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    PUBLISHED = "published"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class Priority(str, enum.Enum):
    BREAKING = "breaking"
    URGENT = "urgent"
    STANDARD = "standard"
    FILLER = "filler"


class DeckType(str, enum.Enum):
    LEAD_STORY = "lead_story"
    SECOND_LEAD = "second_lead"
    FLYER = "flyer"
    ANCHOR = "anchor"
    SINGLE_COLUMN = "single_column"


class Story(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "stories"

    external_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    headline: Mapped[str] = mapped_column(String(255), nullable=False)
    byline: Mapped[str] = mapped_column(String(128), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    status: Mapped[StoryStatus] = mapped_column(
        Enum(StoryStatus, name="story_status"),
        default=StoryStatus.DRAFT,
        index=True,
        nullable=False,
    )
    priority: Mapped[Priority] = mapped_column(
        Enum(Priority, name="priority"),
        default=Priority.STANDARD,
        index=True,
        nullable=False,
    )
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Editorial placement hints (from CMS placement_metadata)
    deck_type: Mapped[DeckType | None] = mapped_column(Enum(DeckType, name="deck_type"))
    preferred_page: Mapped[int | None] = mapped_column(Integer)

    edition_id: Mapped[uuid.UUID | None] = mapped_column(
        PortableUUID(), ForeignKey("editions.id"), index=True
    )

    images: Mapped[list["StoryImage"]] = relationship(
        back_populates="story", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        try:
            return f"<Story {self.headline[:40]!r} [{self.status.value}]>"
        except Exception:
            return f"<Story id={getattr(self, 'id', '?')}>"


class StoryImage(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "story_images"

    story_id: Mapped[uuid.UUID] = mapped_column(
        PortableUUID(), ForeignKey("stories.id", ondelete="CASCADE"), index=True
    )
    image_id: Mapped[str | None] = mapped_column(String(64))  # external ID
    s3_key: Mapped[str] = mapped_column(String(512), nullable=False)
    url: Mapped[str | None] = mapped_column(String(1024))
    caption: Mapped[str | None] = mapped_column(String(512))
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dpi: Mapped[int | None] = mapped_column(Integer)

    story: Mapped[Story] = relationship(back_populates="images")

    def __repr__(self) -> str:
        return f"<StoryImage {self.s3_key!r} primary={self.is_primary}>"
