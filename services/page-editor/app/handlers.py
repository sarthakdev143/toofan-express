"""Event handlers for the Page Editor.

Listens for `toofan.page.finalised` events and triggers reverse sync
of component coordinates back to the CMS via the Integration Gateway (M9).
"""
from __future__ import annotations

import uuid

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger

log = get_logger(__name__)


async def on_page_finalised(event: Event) -> None:
    """When a page is finalised, queue it for reverse sync to CMS."""
    payload = event.payload
    page_id = payload.get("page_id")
    if not page_id:
        log.warning("handler.page_finalised.missing_page_id", payload=payload)
        return

    log.info("handler.page_finalised.received", page_id=page_id)

    # In production, fetch all story components on this page and call
    # the Integration Gateway to PUT /stories/{id}/placement on the CMS.
    # For now we just emit a CMS_REVERSE_SYNCED event for visibility.
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.CMS_REVERSE_SYNCED,
        payload={
            "page_id": page_id,
            "story_count": payload.get("story_count", 0),
            "trigger": "page_finalised",
        },
        source="page-editor",
        trace_id=event.trace_id,
    ))


def register_handlers() -> None:
    bus = get_event_bus()
    bus.subscribe(Topics.PAGE_FINALISED, on_page_finalised)
    log.info("handlers.registered", topics=[Topics.PAGE_FINALISED])
