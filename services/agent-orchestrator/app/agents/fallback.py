"""Fallback Agent - handles automation failures, alerts humans."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class FallbackAgent(BaseAgent):
    name = "fallback"
    trigger_topic = "toofan.agent.fallback"

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        failed_agent = payload.get("failed_agent")
        error = payload.get("error")
        self.log.error("fallback.invoked", failed_agent=failed_agent, error=error)

        # In production: page on-call editor via Slack/PagerDuty/SMS
        await self.emit("toofan.alert.critical", {
            "failed_agent": failed_agent,
            "error": error,
            "page_id": payload.get("page_id"),
            "action": "manual_intervention_required",
        })
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"alert_sent": True, "failed_agent": failed_agent},
        )
