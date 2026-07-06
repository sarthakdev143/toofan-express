"""Kafka event publisher + subscriber base classes.

Events are the canonical inter-service communication mechanism for
long-running workflows (ingestion → scoring → layout → preview → export).

Topics follow the convention: `toofan.<aggregate>.<event>`

Example: `toofan.story.submitted`, `toofan.page.laid_out`, `toofan.pdf.exported`

For the dev environment, we fall back to an in-memory async queue if Kafka
is unavailable. This keeps the developer inner loop fast.
"""
from __future__ import annotations

import asyncio
import json
import uuid
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from toofan_shared.logging import get_logger

log = get_logger(__name__)

Handler = Callable[["Event"], Awaitable[None]]


@dataclass
class Event:
    topic: str
    payload: dict[str, Any]
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    occurred_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    trace_id: str | None = None
    source: str = "toofan"

    def to_json(self) -> str:
        return json.dumps({
            "event_id": self.event_id,
            "topic": self.topic,
            "occurred_at": self.occurred_at,
            "trace_id": self.trace_id,
            "source": self.source,
            "payload": self.payload,
        }, default=str)

    @classmethod
    def from_json(cls, raw: str) -> "Event":
        d = json.loads(raw)
        return cls(
            topic=d["topic"],
            payload=d["payload"],
            event_id=d["event_id"],
            occurred_at=d["occurred_at"],
            trace_id=d.get("trace_id"),
            source=d.get("source", "toofan"),
        )


class EventBus:
    """In-process async event bus. Drop-in stand-in for Kafka in dev.

    For production, swap `publish()` to use `aiokafka.AIOKafkaProducer`
    and run consumers as a separate worker process.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = defaultdict(list)
        self._queue: asyncio.Queue[Event] = asyncio.Queue()
        self._running = False

    def subscribe(self, topic: str, handler: Handler) -> None:
        self._handlers[topic].append(handler)
        log.info("event.subscribed", topic=topic, handler=handler.__qualname__)

    async def publish(self, event: Event) -> None:
        await self._queue.put(event)
        log.debug("event.published", topic=event.topic, event_id=event.event_id)

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        asyncio.create_task(self._dispatch_loop())
        log.info("event.bus.started")

    async def stop(self) -> None:
        self._running = False
        log.info("event.bus.stopped")

    async def _dispatch_loop(self) -> None:
        while self._running:
            try:
                event = await asyncio.wait_for(self._queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue

            handlers = self._handlers.get(event.topic, [])
            for handler in handlers:
                try:
                    await handler(event)
                except Exception:
                    log.exception("event.handler.failed", topic=event.topic, handler=handler.__qualname__)

            self._queue.task_done()


# Module-level singleton
_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus


# --- Topic constants ---

class Topics:
    STORY_SUBMITTED = "toofan.story.submitted"
    STORY_SCORED = "toofan.story.scored"
    STORY_ASSIGNED = "toofan.story.assigned"
    PAGE_LAITOUT_REQUESTED = "toofan.page.layout_requested"
    PAGE_LAIT_OUT = "toofan.page.laid_out"
    PAGE_EDITED = "toofan.page.edited"
    PAGE_FINALISED = "toofan.page.finalised"
    PDF_EXPORTED = "toofan.pdf.exported"
    PREFLIGHT_FAILED = "toofan.preflight.failed"
    HOTFOLDER_DELIVERED = "toofan.hotfolder.delivered"
    CMS_REVERSE_SYNCED = "toofan.cms.reverse_synced"
    AGENT_FALLBACK = "toofan.agent.fallback"
