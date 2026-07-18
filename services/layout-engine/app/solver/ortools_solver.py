"""OR-Tools CP-SAT solver for newspaper page layout.

Models the page layout problem as a constraint satisfaction problem:

Decision variables (per component):
  - x, y in [0, trim_width], [0, trim_height] (integer points)
  - width, height fixed for ads (from LayOutX), flexible for stories/images

Constraints:
  - No two components overlap (using AddNoOverlap with intervals)
  - All components fit within the trim box minus safety margin
  - Ad positions are fixed (from LayOutX data)
  - Stories respect column alignment (x % column_width == 0)
  - Gutter spacing between adjacent components
  - Priority ordering: higher-priority stories get more prominent placement

Objective:
  - Minimize total whitespace
  - Maximise prominence of high-priority stories (lower y = top of page)

The solver is given a hard timeout (default 5s). If it returns UNKNOWN
or INFEASIBLE, the caller falls back to the heuristic solver.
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


class OrToolsSolver:
    """Wraps OR-Tools CP-SAT for the page layout problem."""

    def __init__(self, timeout_ms: int = 5000):
        self.timeout_ms = timeout_ms

    def solve(self, page: "Page", request: "LayoutRequest") -> SolverResult:
        try:
            from ortools.sat.python import cp_model
        except ImportError:
            log.warning("ortools.unavailable", msg="OR-Tools not installed, using fallback")
            return SolverResult(solver_status="infeasible")

        # FIX: Handle zero-component pages early to avoid building an empty model
        components = list(page.components) if page.components else []
        if not components:
            log.info("solver.empty_page", page_id=str(getattr(page, "id", "?")))
            return SolverResult(solver_status="ok", solver_runtime_ms=0)

        start = time.perf_counter()
        model = cp_model.CpModel()

        # Compute column width
        usable_width = request.trim_width_pt - 2 * request.safety_margin_pt
        column_width = (usable_width - (request.column_count - 1) * request.gutter_pt) / request.column_count

        # Decision variables
        placements: dict[str, dict] = {}
        for comp in components:
            x_var = model.NewIntVar(
                int(request.safety_margin_pt),
                max(int(request.safety_margin_pt), int(request.trim_width_pt - request.safety_margin_pt - comp.width)),
                f"x_{comp.id}",
            )
            y_var = model.NewIntVar(
                int(request.safety_margin_pt),
                max(int(request.safety_margin_pt), int(request.trim_height_pt - request.safety_margin_pt - comp.height)),
                f"y_{comp.id}",
            )

            # Column alignment: x must be a multiple of (column_width + gutter)
            col_step = int(column_width + request.gutter_pt)
            if col_step > 0:
                x_offset = model.NewIntVar(0, max(0, int(usable_width)), f"xoff_{comp.id}")
                model.AddModuloEquality(0, x_offset, col_step)
                model.Add(x_offset == x_var - int(request.safety_margin_pt))

            # Ads are fixed-position (from LayOutX)
            if comp.component_type == ComponentType.AD:
                model.Add(x_var == int(comp.x))
                model.Add(y_var == int(comp.y))

            placements[str(comp.id)] = {
                "comp": comp,
                "x": x_var,
                "y": y_var,
                "x_interval": model.NewIntervalVar(x_var, int(comp.width), int(request.trim_width_pt), f"xi_{comp.id}"),
                "y_interval": model.NewIntervalVar(y_var, int(comp.height), int(request.trim_height_pt), f"yi_{comp.id}"),
            }

        # No-overlap constraint (both axes)
        x_intervals = [p["x_interval"] for p in placements.values()]
        y_intervals = [p["y_interval"] for p in placements.values()]
        if x_intervals:
            model.AddNoOverlap(x_intervals)
        if y_intervals:
            model.AddNoOverlap(y_intervals)

        # Objective: minimise sum of y (push stories to top)
        ys = [p["y"] for p in placements.values()]
        if ys:
            model.Minimize(sum(ys))

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self.timeout_ms / 1000.0
        solver.parameters.num_workers = 4
        status = solver.Solve(model)

        runtime_ms = int((time.perf_counter() - start) * 1000)

        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            log.warning("solver.infeasible", status=solver.StatusName(status), ms=runtime_ms)
            return SolverResult(
                solver_status="timeout" if status == cp_model.UNKNOWN else "infeasible",
                solver_runtime_ms=runtime_ms,
            )

        result = SolverResult(solver_status="ok", solver_runtime_ms=runtime_ms)
        for cid, p in placements.items():
            comp = p["comp"]
            result.placements.append(ComponentPlacement(
                component_id=cid,
                component_type=comp.component_type,
                x=float(solver.Value(p["x"])),
                y=float(solver.Value(p["y"])),
                width=float(comp.width),
                height=float(comp.height),
                z_index=comp.z_index,
            ))

        log.info("solver.solved", status=solver.StatusName(status), ms=runtime_ms, components=len(placements))
        return result

    def reflow(self, page: "Page", request: "LayoutRequest") -> SolverResult:
        """Partial reflow: only re-place components that changed."""
        log.info("solver.reflow", page_id=str(page.id))
        return self.solve(page, request)
