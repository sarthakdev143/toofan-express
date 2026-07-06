"""Page and PageComponent models — output of the Layout Engine (M3).

A page belongs to an edition. It contains many page_components (stories,
images, ads) each with absolute coordinates in points (1 pt = 1/72 inch).

Coordinate system: origin at top-left of the trim box, y-axis pointing down.
"""
from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from toofan_shared.db import Base
from toofan_shared.models._mixins import PortableUUID, UUIDPKMixin, TimestampMixin

if TYPE_CHECKING:
    from toofan_shared.models.edition import Edition


class PageStatus(str, enum.Enum):
    EMPTY = "empty"
    AUTO_LAITOUT = "auto_laid"
    EDITED = "edited"
    LOCKED = "locked"
    FINALISED = "finalised"
    EXPORTED = "exported"


class ComponentType(str, enum.Enum):
    STORY = "story"
    IMAGE = "image"
    AD = "ad"
    HEADLINE = "headline"
    PHOTO_CAPTION = "photo_caption"
    INFOGRAPHIC = "infographic"


class Page(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "pages"

    edition_id: Mapped[uuid.UUID] = mapped_column(
        PortableUUID(), ForeignKey("editions.id", ondelete="CASCADE"), index=True
    )
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[PageStatus] = mapped_column(
        Enum(PageStatus, name="page_status"),
        default=PageStatus.EMPTY,
        nullable=False,
    )
    # Locked by an editor for exclusive editing (Redis-backed distributed lock)
    locked_by: Mapped[str | None] = mapped_column(String(64))
    # Snapshot of the layout JSON for fast restore / undo
    layout_snapshot: Mapped[dict | None] = mapped_column(JSON)
    # Solver metadata: runtime_ms, status, constraints_violated, etc.
    solver_metadata: Mapped[dict | None] = mapped_column(JSON)

    edition: Mapped["Edition"] = relationship(back_populates="pages")
    components: Mapped[list["PageComponent"]] = relationship(
        back_populates="page", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Page #{self.page_number} [{self.status.value}]>"


class PageComponent(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "page_components"

    page_id: Mapped[uuid.UUID] = mapped_column(
        PortableUUID(), ForeignKey("pages.id", ondelete="CASCADE"), index=True
    )
    component_type: Mapped[ComponentType] = mapped_column(
        Enum(ComponentType, name="component_type"), nullable=False
    )
    # Reference to the underlying entity (story_id, image_id, ad_id)
    ref_id: Mapped[uuid.UUID | None] = mapped_column(PortableUUID(), index=True)
    # Absolute geometry in points
    x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    width: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)
    z_index: Mapped[int] = mapped_column(Integer, default=0)
    # Free-form styling/attrs (font, colour, alignment, image cropping, etc.)
    style: Mapped[dict | None] = mapped_column(JSON)
    # Editorial flags
    is_locked: Mapped[bool] = mapped_column(default=False)
    manual_override: Mapped[bool] = mapped_column(default=False)

    page: Mapped[Page] = relationship(back_populates="components")

    def __repr__(self) -> str:
        return f"<PageComponent {self.component_type.value} @ ({self.x},{self.y})>"
