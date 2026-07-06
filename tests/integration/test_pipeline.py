"""Cross-service integration tests.

These tests verify that events propagate correctly between services
and that the full pipeline works end-to-end.
"""
from __future__ import annotations

import asyncio
import uuid
from unittest.mock import AsyncMock, patch

import pytest

from toofan_shared.events import Event, Topics, EventBus


@pytest.mark.asyncio
async def test_event_bus_publish_subscribe():
    """Verify events flow from publisher to subscriber."""
    bus = EventBus()
    received: list[Event] = []

    async def handler(event: Event) -> None:
        received.append(event)

    bus.subscribe(Topics.STORY_SUBMITTED, handler)
    await bus.start()

    await bus.publish(Event(
        topic=Topics.STORY_SUBMITTED,
        payload={"story_id": "test-1"},
    ))
    await asyncio.sleep(0.1)  # Let the dispatch loop run

    await bus.stop()
    assert len(received) == 1
    assert received[0].payload["story_id"] == "test-1"


@pytest.mark.asyncio
async def test_multiple_subscribers():
    """Verify multiple subscribers all receive the same event."""
    bus = EventBus()
    received_a: list[Event] = []
    received_b: list[Event] = []

    bus.subscribe(Topics.PAGE_FINALISED, lambda e: received_a.append(e))
    bus.subscribe(Topics.PAGE_FINALISED, lambda e: received_b.append(e))
    await bus.start()

    await bus.publish(Event(
        topic=Topics.PAGE_FINALISED,
        payload={"page_id": str(uuid.uuid4())},
    ))
    await asyncio.sleep(0.1)

    await bus.stop()
    assert len(received_a) == 1
    assert len(received_b) == 1


@pytest.mark.asyncio
async def test_handler_failure_doesnt_block_others():
    """A failing handler shouldn't prevent other handlers from receiving."""
    bus = EventBus()

    async def failing_handler(event: Event) -> None:
        raise RuntimeError("deliberate failure")

    received: list[Event] = []
    bus.subscribe(Topics.PREFLIGHT_FAILED, failing_handler)
    bus.subscribe(Topics.PREFLIGHT_FAILED, lambda e: received.append(e))
    await bus.start()

    await bus.publish(Event(
        topic=Topics.PREFLIGHT_FAILED,
        payload={"error": "test"},
    ))
    await asyncio.sleep(0.1)

    await bus.stop()
    assert len(received) == 1, "Second handler should still receive the event"


@pytest.mark.asyncio
async def test_event_serialization_roundtrip():
    """Events should serialize to JSON and back losslessly."""
    original = Event(
        topic=Topics.PAGE_LAIT_OUT,
        payload={"page_id": str(uuid.uuid4()), "status": "ok", "runtime_ms": 1234},
        source="layout-engine",
        trace_id="trace-abc-123",
    )
    json_str = original.to_json()
    restored = Event.from_json(json_str)

    assert restored.topic == original.topic
    assert restored.payload == original.payload
    assert restored.event_id == original.event_id
    assert restored.trace_id == original.trace_id
    assert restored.source == original.source
