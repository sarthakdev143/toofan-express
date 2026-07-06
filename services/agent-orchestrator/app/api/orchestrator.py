"""Orchestrator API - manual agent triggers and status."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from toofan_shared.logging import get_logger
from app.agents import (
    IngesterAgent, ScorerAgent, LayoutSolverAgent,
    ValidatorAgent, MonitorAgent, SyncAgent, FallbackAgent,
)

router = APIRouter()
log = get_logger(__name__)


class AgentRunRequest(BaseModel):
    agent: str
    payload: dict = {}


AGENTS = {
    "ingester": IngesterAgent,
    "scorer": ScorerAgent,
    "layout_solver": LayoutSolverAgent,
    "validator": ValidatorAgent,
    "monitor": MonitorAgent,
    "sync": SyncAgent,
    "fallback": FallbackAgent,
}


@router.get("/agents")
async def list_agents() -> list[dict]:
    return [
        {"name": cls.name, "trigger_topic": cls.trigger_topic}
        for cls in AGENTS.values()
    ]


@router.post("/run")
async def run_agent(payload: AgentRunRequest) -> dict:
    agent_cls = AGENTS.get(payload.agent)
    if not agent_cls:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Unknown agent: {payload.agent}")
    agent = agent_cls()
    result = await agent.execute(payload.payload)
    return {
        "agent": result.agent_name,
        "success": result.success,
        "duration_ms": result.duration_ms,
        "output": result.output,
        "error": result.error,
    }
