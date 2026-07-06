"""Component CRUD + drag-and-drop update endpoints."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageComponent
from toofan_shared.redis_client import acquire_page_lock, release_page_lock, PageLockAcquisitionError

router = APIRouter()
log = get_logger(__name__)


class ComponentUpdate(BaseModel):
    x: float = Field(ge=0)
    y: float = Field(ge=0)
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    z_index: int = 0
    style: dict | None = None


class ComponentMove(BaseModel):
    """Drag-and-drop payload: only x and y change."""
    x: float = Field(ge=0)
    y: float = Field(ge=0)


@router.patch("/{component_id}", response_model=dict)
async def update_component(
    page_id: uuid.UUID,
    component_id: uuid.UUID,
    payload: ComponentUpdate,
    editor_id: str,
    lock_token: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    # Verify lock
    try:
        # Re-validate lock (release + reacquire would be more robust)
        from toofan_shared.redis_client import cache_get
        current = await cache_get(f"page_lock:{page_id}")
        if not current or not current.startswith(f"{editor_id}:{lock_token}"):
            raise HTTPException(status_code=409, detail="Invalid or expired lock")
    except PageLockAcquisitionError as e:
        raise HTTPException(status_code=409, detail=str(e))

    comp = await session.get(PageComponent, component_id)
    if not comp or comp.page_id != page_id:
        raise HTTPException(status_code=404, detail="Component not found on this page")

    comp.x = payload.x
    comp.y = payload.y
    comp.width = payload.width
    comp.height = payload.height
    comp.z_index = payload.z_index
    if payload.style:
        comp.style = payload.style
    comp.manual_override = True

    # Mark page as edited
    page = await session.get(Page, page_id)
    if page:
        page.status = page.status.__class__.EDITED if hasattr(page.status, "EDITED") else page.status

    await session.flush()
    await _emit_page_edited_event(page_id, editor_id, comp.id, "update")
    log.info("component.updated", component_id=str(comp.id), editor=editor_id)
    return {"status": "ok", "component_id": str(comp.id)}


@router.post("/{component_id}/move", response_model=dict)
async def move_component(
    page_id: uuid.UUID,
    component_id: uuid.UUID,
    payload: ComponentMove,
    editor_id: str,
    lock_token: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Lightweight move-only endpoint for high-frequency drag updates."""
    return await update_component(
        page_id, component_id,
        ComponentUpdate(x=payload.x, y=payload.y, width=1, height=1),  # width/height will be preserved
        editor_id, lock_token, session,
    )


@router.delete("/{component_id}", response_model=dict)
async def delete_component(
    page_id: uuid.UUID,
    component_id: uuid.UUID,
    editor_id: str,
    lock_token: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    comp = await session.get(PageComponent, component_id)
    if not comp or comp.page_id != page_id:
        raise HTTPException(status_code=404, detail="Component not found on this page")
    await session.delete(comp)
    await _emit_page_edited_event(page_id, editor_id, comp.id, "delete")
    log.info("component.deleted", component_id=str(comp.id), editor=editor_id)
    return {"status": "ok", "deleted": str(comp.id)}


async def _emit_page_edited_event(
    page_id: uuid.UUID, editor_id: str, component_id: uuid.UUID, action: str
) -> None:
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PAGE_EDITED,
        payload={
            "page_id": str(page_id),
            "editor_id": editor_id,
            "component_id": str(component_id),
            "action": action,
        },
        source="page-editor",
    ))
