"""Sync Agent - pushes reverse updates to CMS on editorial save."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class SyncAgent(BaseAgent):
    name = "sync"
    trigger_topic = "toofan.page.finalised"

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        page_id = payload.get("page_id")
        # In production: fetch all story components on page, call integration-gateway PUT /cms/stories/{id}/placement
        await self.emit("toofan.cms.reverse_synced", {
            "page_id": page_id, "synced_count": payload.get("story_count", 0),
        })
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"synced_count": payload.get("story_count", 0)},
        )
