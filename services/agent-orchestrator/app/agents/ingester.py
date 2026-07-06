"""Ingester Agent - fetches and cleans CMS data."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class IngesterAgent(BaseAgent):
    name = "ingester"
    trigger_topic = "toofan.cron.intake"  # scheduled every 5 min

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        edition_date = payload.get("edition_date")
        if not edition_date:
            return AgentResult(
                agent_name=self.name, success=False,
                error="edition_date required", duration_ms=0,
            )

        # In production: call integration-gateway to fetch stories
        # For dev: just emit a fake ingested event
        await self.emit("toofan.story.submitted", {
            "story_count": 3,
            "edition_date": edition_date,
        })
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"stories_ingested": 3, "edition_date": edition_date},
        )
