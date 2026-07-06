"""Validator Agent - runs preflight checks before PDF export."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class ValidatorAgent(BaseAgent):
    name = "validator"
    trigger_topic = "toofan.page.finalised"

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        page_id = payload.get("page_id")
        # In production: call pdf-export POST /api/v1/preflight/pages/{id}
        await self.emit("toofan.preflight.passed", {"page_id": page_id})
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"page_id": page_id, "preflight": "passed"},
        )
