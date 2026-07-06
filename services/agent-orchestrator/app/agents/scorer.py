"""Scorer Agent - applies rules engine, computes priority scores."""
from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent, AgentResult


class ScorerAgent(BaseAgent):
    name = "scorer"
    trigger_topic = "toofan.story.submitted"

    async def run(self, payload: dict[str, Any]) -> AgentResult:
        story_count = payload.get("story_count", 0)
        self.log.info("scorer.running", stories=story_count)
        # In production: fetch each story, compute score, persist, emit events
        await self.emit("toofan.story.scored", {
            "scored_count": story_count,
            "avg_score": 65,
        })
        return AgentResult(
            agent_name=self.name, success=True, duration_ms=0,
            output={"scored_count": story_count},
        )
