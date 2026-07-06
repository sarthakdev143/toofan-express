"""Event handlers - dispatch events to agents."""
from __future__ import annotations

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger

from app.agents import (
    IngesterAgent, ScorerAgent, LayoutSolverAgent,
    ValidatorAgent, SyncAgent, FallbackAgent,
)

log = get_logger(__name__)

# Map trigger topics to agent classes
TRIGGERS = {
    Topics.STORY_SUBMITTED: ScorerAgent,
    Topics.STORY_ASSIGNED: LayoutSolverAgent,
    Topics.PAGE_FINALISED: [ValidatorAgent, SyncAgent],  # run both
    Topics.AGENT_FALLBACK: FallbackAgent,
}


async def _dispatch(event: Event) -> None:
    agent_classes = TRIGGERS.get(event.topic)
    if not agent_classes:
        return
    if not isinstance(agent_classes, list):
        agent_classes = [agent_classes]
    for cls in agent_classes:
        agent = cls()
        result = await agent.execute(event.payload)
        if not result.success:
            # Emit fallback event
            bus = get_event_bus()
            await bus.publish(Event(
                topic=Topics.AGENT_FALLBACK,
                payload={
                    "failed_agent": cls.name,
                    "error": result.error,
                    "original_event": event.topic,
                },
                source="agent-orchestrator",
                trace_id=event.trace_id,
            ))


def register_handlers() -> None:
    bus = get_event_bus()
    for topic in TRIGGERS:
        bus.subscribe(topic, _dispatch)
    log.info("handlers.registered", topics=list(TRIGGERS.keys()))
