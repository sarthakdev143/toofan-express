"""Page + Layout DTOs."""
from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from toofan_shared.models.page import ComponentType, PageStatus


class PageComponentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    component_type: ComponentType
    ref_id: uuid.UUID | None
    x: float
    y: float
    width: float
    height: float
    z_index: int
    style: dict | None
    is_locked: bool
    manual_override: bool


class PageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    edition_id: uuid.UUID
    page_number: int
    status: PageStatus
    locked_by: str | None
    layout_snapshot: dict | None
    components: list[PageComponentOut] = Field(default_factory=list)
    updated_at: datetime


class LayoutRequest(BaseModel):
    page_id: uuid.UUID
    trim_width_pt: float = Field(default=1644.1, description="580 mm in points")
    trim_height_pt: float = Field(default=1077.2, description="380 mm in points")
    bleed_pt: float = 8.5
    safety_margin_pt: float = 28.35
    column_count: int = Field(default=6, ge=1, le=12)
    gutter_pt: float = 18.0
    solver_timeout_ms: int = Field(default=5000, ge=100, le=60000)


class LayoutResult(BaseModel):
    page_id: uuid.UUID
    components: list[PageComponentOut]
    solver_status: str  # ok | infeasible | timeout | fallback
    solver_runtime_ms: int
    constraints_violated: list[str] = Field(default_factory=list)
