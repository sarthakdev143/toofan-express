"""Layout solver endpoints (updated with metrics)."""
from __future__ import annotations

import time
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageStatus
from toofan_shared.schemas.page import LayoutRequest, LayoutResult
from app.metrics import SOLVER_RUNTIME, SOLVER_REQUESTS, COMPONENTS_PER_PAGE, ACTIVE_SOLVES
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

    ACTIVE_SOLVES.inc()
    start = time.perf_counter()
    try:
        solver = OrToolsSolver(timeout_ms=payload.solver_timeout_ms)
        result = solver.solve(page, payload)
        algorithm = "ortools"

        if result.solver_status in ("infeasible", "timeout"):
            log.warning("layout.fallback", page_id=str(page.id), status=result.solver_status)
            result = FallbackHeuristic().solve(page, payload)
            result.solver_status = "fallback"
            algorithm = "fallback"

        result.solver_runtime_ms = int((time.perf_counter() - start) * 1000)
        SOLVER_RUNTIME.labels(algorithm=algorithm).observe(result.solver_runtime_ms)
        SOLVER_REQUESTS.labels(status=result.solver_status).inc()
        COMPONENTS_PER_PAGE.observe(len(result.components))

        page.status = PageStatus.AUTO_LAITOUT if result.solver_status in ("ok", "fallback") else page.status
        page.solver_metadata = {
            "status": result.solver_status,
            "runtime_ms": result.solver_runtime_ms,
            "algorithm": algorithm,
            "constraints_violated": result.constraints_violated,
        }
        await session.flush()

        bus = get_event_bus()
        await bus.publish(Event(
            topic=Topics.PAGE_LAIT_OUT,
            payload={
                "page_id": str(page.id),
                "status": result.solver_status,
                "runtime_ms": result.solver_runtime_ms,
                "algorithm": algorithm,
            },
            source="layout-engine",
        ))
        log.info("layout.solved", page_id=str(page.id), status=result.solver_status, ms=result.solver_runtime_ms)
        return result
    finally:
        ACTIVE_SOLVES.dec()


@router.post("/reflow", response_model=LayoutResult)
async def partial_reflow(
    payload: LayoutRequest,
    session: AsyncSession = Depends(get_session),
) -> LayoutResult:
    page = await session.get(Page, payload.page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    solver = OrToolsSolver(timeout_ms=payload.solver_timeout_ms)
    result = solver.reflow(page, payload)
    log.info("layout.reflowed", page_id=str(page.id), status=result.solver_status)
    return result
