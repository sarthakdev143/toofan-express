"""Layout solver endpoints."""
from __future__ import annotations

import uuid
import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageStatus
from toofan_shared.schemas.page import LayoutRequest, LayoutResult
from app.solver import OrToolsSolver, FallbackHeuristic

router = APIRouter()
log = get_logger(__name__)


@router.post("/solve", response_model=LayoutResult)
async def solve_layout(
    payload: LayoutRequest,
    session: AsyncSession = Depends(get_session),
) -> LayoutResult:
    page = await session.get(Page, payload.page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")

    start = time.perf_counter()
    solver = OrToolsSolver(timeout_ms=payload.solver_timeout_ms)
    result = solver.solve(page, payload)
    runtime_ms = int((time.perf_counter() - start) * 1000)

    if result.solver_status == "infeasible" or result.solver_status == "timeout":
        log.warning("layout.fallback", page_id=str(page.id), status=result.solver_status)
        fallback = FallbackHeuristic()
        result = fallback.solve(page, payload)
        result.solver_status = "fallback"

    result.solver_runtime_ms = runtime_ms

    # Update page state
    page.status = PageStatus.AUTO_LAITOUT if result.solver_status in ("ok", "fallback") else page.status
    page.solver_metadata = {
        "status": result.solver_status,
        "runtime_ms": runtime_ms,
        "constraints_violated": result.constraints_violated,
    }
    await session.flush()

    # Emit event for downstream services (Page Editor, Preview Renderer)
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PAGE_LAIT_OUT,
        payload={
            "page_id": str(page.id),
            "status": result.solver_status,
            "runtime_ms": runtime_ms,
        },
        source="layout-engine",
    ))
    log.info("layout.solved", page_id=str(page.id), status=result.solver_status, ms=runtime_ms)
    return result


@router.post("/reflow", response_model=LayoutResult)
async def partial_reflow(
    payload: LayoutRequest,
    session: AsyncSession = Depends(get_session),
) -> LayoutResult:
    """Re-run solver for a single component change (late-breaking updates)."""
    page = await session.get(Page, payload.page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    solver = OrToolsSolver(timeout_ms=payload.solver_timeout_ms)
    result = solver.reflow(page, payload)
    log.info("layout.reflowed", page_id=str(page.id), status=result.solver_status)
    return result
