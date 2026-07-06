"""Event handlers for the Layout Engine.

Subscribes to `toofan.story.assigned` events and triggers a layout solve
for the affected page. This decouples the Editorial Palette (M2) from
the Layout Engine (M3) - they communicate only via events.
"""
from __future__ import annotations

import uuid

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger

log = get_logger(__name__)


async def on_story_assigned(event: Event) -> None:
    """When a story is assigned to a page, trigger a layout solve."""
    payload = event.payload
    page_id_str = payload.get("page_id")
    story_id_str = payload.get("story_id")
    if not page_id_str or not story_id_str:
        log.warning("handler.story_assigned.missing_fields", payload=payload)
        return

    try:
        page_id = uuid.UUID(page_id_str)
    except ValueError:
        log.error("handler.story_assigned.bad_uuid", page_id=page_id_str)
        return

    log.info(
        "handler.story_assigned.received",
        page_id=page_id_str,
        story_id=story_id_str,
        deck_type=payload.get("deck_type"),
    )

    # In production: enqueue a solve request via Kafka or call the API directly
    # For now we just emit a layout_requested event for the Agent Orchestrator
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PAGE_LAITOUT_REQUESTED,
        payload={"page_id": page_id_str, "story_id": story_id_str, "trigger": "story_assigned"},
        source="layout-engine",
        trace_id=event.trace_id,
    ))


def register_handlers() -> None:
    bus = get_event_bus()
    bus.subscribe(Topics.STORY_ASSIGNED, on_story_assigned)
    log.info("handlers.registered", topics=[Topics.STORY_ASSIGNED])
