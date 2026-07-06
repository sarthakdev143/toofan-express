"""Partial reflow strategy for late-breaking news updates.

When a story is added or removed after the initial layout is generated,
we don't want to re-solve the entire page. This module computes the
minimal set of components that need to be re-placed and runs the solver
only on those.

Strategy:
  1. Snapshot the current layout (post-edit state).
  2. Identify "affected" components: the changed component + any that
     overlap with its new bounding box.
  3. Remove affected components from the layout.
  4. Re-run the solver on the affected region only (a smaller sub-problem).
  5. Merge the partial result back into the full layout.

This typically reduces re-solve time from 5s to <500ms, which is critical
for the 4 AM deadline rush when late-breaking news arrives.
"""
from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from toofan_shared.logging import get_logger
from toofan_shared.models.page import ComponentType

from app.solver.base import SolverResult, ComponentPlacement

if TYPE_CHECKING:
    from toofan_shared.models.page import Page, PageComponent
    from toofan_shared.schemas.page import LayoutRequest

log = get_logger(__name__)


class ReflowService:
    """Computes the minimal set of components to re-place after an edit."""

    def compute_affected(
        self,
        page: "Page",
        changed_component_id: uuid.UUID,
        new_x: float,
        new_y: float,
        new_width: float,
        new_height: float,
    ) -> list[uuid.UUID]:
        """Return the IDs of components that overlap with the changed one's new bbox."""
        affected: list[uuid.UUID] = [changed_component_id]
        for comp in page.components:
            if comp.id == changed_component_id:
                continue
            if self._overlaps(comp, new_x, new_y, new_width, new_height):
                affected.append(comp.id)
        log.info("reflow.affected", changed=str(changed_component_id), affected_count=len(affected))
        return affected

    @staticmethod
    def _overlaps(comp: "PageComponent", x: float, y: float, w: float, h: float) -> bool:
        return not (
            comp.x + comp.width <= x
            or x + w <= comp.x
            or comp.y + comp.height <= y
            or y + h <= comp.y
        )

    def merge_partial(
        self,
        full_layout: SolverResult,
        partial: SolverResult,
        affected_ids: list[uuid.UUID],
    ) -> SolverResult:
        """Replace affected components in full_layout with partial result."""
        affected_str = {str(aid) for aid in affected_ids}
        merged = [
            p for p in full_layout.placements
            if p.component_id not in affected_str
        ]
        merged.extend(partial.placements)
        return SolverResult(
            placements=merged,
            solver_status=partial.solver_status,
            solver_runtime_ms=partial.solver_runtime_ms,
            constraints_violated=partial.constraints_violated,
        )
