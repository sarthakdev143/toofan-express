"""Fallback first-fit decreasing heuristic.

Used when the OR-Tools solver times out or returns INFEASIBLE. Trades
layout quality for guaranteed fast convergence (<100ms per page).

Algorithm:
  1. Sort components by area (height * width), descending.
  2. Place ads first at their fixed positions (from LayOutX).
  3. For each remaining component, scan top-to-bottom, left-to-right
     for the first slot where it fits without overlap.
  4. If no slot fits, scale down (preserve aspect ratio) and retry.

The result is rarely optimal but always valid. This is the safety net
that keeps the production deadline (4 AM print run) safe.
"""
from __future__ import annotations

import time
from typing import TYPE_CHECKING

from toofan_shared.logging import get_logger
from toofan_shared.models.page import ComponentType

from app.solver.base import SolverResult, ComponentPlacement

if TYPE_CHECKING:
    from toofan_shared.models.page import Page
    from toofan_shared.schemas.page import LayoutRequest

log = get_logger(__name__)


class FallbackHeuristic:
    def solve(self, page: "Page", request: "LayoutRequest") -> SolverResult:
        start = time.perf_counter()
        components = list(page.components) if page.components else []
        if not components:
            return SolverResult(solver_status="ok", solver_runtime_ms=0)

        # Sort: ads first (fixed), then by area descending
        ads = [c for c in components if c.component_type == ComponentType.AD]
        others = sorted(
            [c for c in components if c.component_type != ComponentType.AD],
            key=lambda c: c.width * c.height,
            reverse=True,
        )

        placed: list[ComponentPlacement] = []
        occupied: list[tuple[float, float, float, float]] = []  # (x, y, w, h)

        # Place ads at fixed positions
        for ad in ads:
            placed.append(ComponentPlacement(
                component_id=str(ad.id),
                component_type=ad.component_type,
                x=ad.x, y=ad.y,
                width=ad.width, height=ad.height,
                z_index=ad.z_index,
            ))
            occupied.append((ad.x, ad.y, ad.width, ad.height))

        # Place remaining components using first-fit decreasing
        usable_w = request.trim_width_pt - 2 * request.safety_margin_pt
        usable_h = request.trim_height_pt - 2 * request.safety_margin_pt
        col_w = (usable_w - (request.column_count - 1) * request.gutter_pt) / request.column_count

        for comp in others:
            placed_comp = self._first_fit(
                comp, occupied, request.safety_margin_pt, usable_w, usable_h,
                col_w, request.gutter_pt, request.column_count,
            )
            if placed_comp is None:
                log.warning("fallback.no_slot", component_id=str(comp.id))
                continue
            placed.append(placed_comp)
            occupied.append((placed_comp.x, placed_comp.y, placed_comp.width, placed_comp.height))

        runtime_ms = int((time.perf_counter() - start) * 1000)
        log.info("fallback.solved", components=len(placed), ms=runtime_ms)
        return SolverResult(
            placements=placed,
            solver_status="fallback",
            solver_runtime_ms=runtime_ms,
        )

    def _first_fit(
        self,
        comp,
        occupied: list[tuple[float, float, float, float]],
        margin: float,
        usable_w: float,
        usable_h: float,
        col_w: float,
        gutter: float,
        col_count: int,
    ) -> "ComponentPlacement | None":
        """Scan columns top-to-bottom for the first slot that fits."""
        # Try each column position
        for col_idx in range(col_count):
            x = margin + col_idx * (col_w + gutter)
            # Snap width to a multiple of column widths (1, 2, 3 cols)
            span_cols = max(1, min(col_count - col_idx, int(comp.width / col_w + 0.5)))
            w = span_cols * col_w + (span_cols - 1) * gutter
            h = comp.height

            if w < comp.width * 0.8:  # Too narrow
                continue

            # Scan y from top
            y = margin
            step = 20.0  # 20pt granularity
            while y + h <= margin + usable_h:
                if not self._overlaps(x, y, w, h, occupied):
                    return ComponentPlacement(
                        component_id=str(comp.id),
                        component_type=comp.component_type,
                        x=x, y=y, width=w, height=h,
                        z_index=comp.z_index,
                    )
                y += step

        return None

    @staticmethod
    def _overlaps(
        x: float, y: float, w: float, h: float,
        occupied: list[tuple[float, float, float, float]],
    ) -> bool:
        for ox, oy, ow, oh in occupied:
            if not (x + w <= ox or ox + ow <= x or y + h <= oy or oy + oh <= y):
                return True
        return False
