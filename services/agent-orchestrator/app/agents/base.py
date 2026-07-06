"""Base agent class - all agents inherit from this."""
from __future__ import annotations

import abc
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from toofan_shared.events import Event, get_event_bus
from toofan_shared.logging import get_logger


@dataclass
class AgentResult:
    agent_name: str
    success: bool
    duration_ms: int
    output: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class BaseAgent(abc.ABC):
    """Common interface for all Toofan Express agents."""

    name: str = "base-agent"
    trigger_topic: str | None = None  # Event topic that triggers this agent

    def __init__(self) -> None:
        self.log = get_logger(f"agent.{self.name}")
        self.id = str(uuid.uuid4())

    @abc.abstractmethod
    async def run(self, payload: dict[str, Any]) -> AgentResult:
        """Execute the agent's task. Returns AgentResult."""
        ...

    async def execute(self, payload: dict[str, Any]) -> AgentResult:
        """Wrapper that adds timing + error handling."""
        start = time.perf_counter()
        try:
            self.log.info("agent.start", agent=self.name, payload_keys=list(payload.keys()))
            result = await self.run(payload)
            result.duration_ms = int((time.perf_counter() - start) * 1000)
            self.log.info("agent.complete", agent=self.name, success=result.success, ms=result.duration_ms)
            return result
        except Exception as e:
            self.log.exception("agent.failed", agent=self.name)
            return AgentResult(
                agent_name=self.name,
                success=False,
                duration_ms=int((time.perf_counter() - start) * 1000),
                error=str(e),
            )

    async def emit(self, topic: str, payload: dict) -> None:
        bus = get_event_bus()
        await bus.publish(Event(
            topic=topic,
            payload=payload,
            source=f"agent:{self.name}",
        ))
