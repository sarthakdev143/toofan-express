"""Layout Solver Agent - triggers OR-Tools solver via Layout Engine API."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class LayoutSolverAgent(BaseAgent):
    name = "layout_solver"
    trigger_topic = "toofan.story.assigned"

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        page_id = payload.get("page_id")
        if not page_id:
            return AgentResult(agent_name=self.name, success=False, error="page_id required", duration_ms=0)
        # In production: call layout-engine POST /api/v1/layout/solve
        await self.emit("toofan.page.laid_out", {
            "page_id": page_id, "status": "ok", "runtime_ms": 1200,
        })
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"page_id": page_id, "status": "ok"},
        )
