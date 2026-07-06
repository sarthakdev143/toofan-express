"""Common types for layout solvers."""
from __future__ import annotations

from dataclasses import dataclass, field

from toofan_shared.models.page import ComponentType


@dataclass
class ComponentPlacement:
    component_id: str
    component_type: ComponentType
    x: float
    y: float
    width: float
    height: float
    z_index: int = 0


@dataclass
class SolverResult:
    placements: list[ComponentPlacement] = field(default_factory=list)
    solver_status: str = "ok"  # ok | infeasible | timeout | fallback
    solver_runtime_ms: int = 0
    constraints_violated: list[str] = field(default_factory=list)

    def to_layout_result(self, page_id) -> "dict":
        return {
            "page_id": str(page_id),
            "components": [
                {
                    "id": p.component_id,
                    "component_type": p.component_type.value,
                    "x": p.x, "y": p.y,
                    "width": p.width, "height": p.height,
                    "z_index": p.z_index,
                }
                for p in self.placements
            ],
            "solver_status": self.solver_status,
            "solver_runtime_ms": self.solver_runtime_ms,
            "constraints_violated": self.constraints_violated,
        }
