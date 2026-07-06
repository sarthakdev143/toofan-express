"""Event handlers for the Monitoring Service.

Subscribes to ALL pipeline events and updates metrics accordingly.
This is the central aggregation point for platform observability.
"""
from __future__ import annotations

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger

from app.metrics_store import (
    PIPELINE_EVENTS,
    SOLVER_RUNTIME_MS,
    PREFLIGHT_FAILURES,
    HOTFOLDER_DELIVERIES,
)

log = get_logger(__name__)


async def _on_event(event: Event) -> None:
    """Generic handler - increments counter for any event."""
    PIPELINE_EVENTS.labels(topic=event.topic).inc()


async def _on_page_laid_out(event: Event) -> None:
    payload = event.payload
    SOLVER_RUNTIME_MS.labels(status=payload.get("status", "unknown")).observe(
        payload.get("runtime_ms", 0)
    )


async def _on_preflight_failed(event: Event) -> None:
    PREFLIGHT_FAILURES.labels(check="preflight").inc()


async def _on_hotfolder_delivered(event: Event) -> None:
    HOTFOLDER_DELIVERIES.labels(
        edition=event.payload.get("edition", "unknown"),
        status="delivered",
    ).inc()


def register_handlers() -> None:
    bus = get_event_bus()

    # Subscribe to all topics for the generic counter
    all_topics = [
        Topics.STORY_SUBMITTED, Topics.STORY_SCORED, Topics.STORY_ASSIGNED,
        Topics.PAGE_LAITOUT_REQUESTED, Topics.PAGE_LAIT_OUT,
        Topics.PAGE_EDITED, Topics.PAGE_FINALISED,
        Topics.PDF_EXPORTED, Topics.PREFLIGHT_FAILED,
        Topics.HOTFOLDER_DELIVERED, Topics.CMS_REVERSE_SYNCED,
        Topics.AGENT_FALLBACK,
    ]
    for t in all_topics:
        bus.subscribe(t, _on_event)

    # Specific handlers for richer metrics
    bus.subscribe(Topics.PAGE_LAIT_OUT, _on_page_laid_out)
    bus.subscribe(Topics.PREFLIGHT_FAILED, _on_preflight_failed)
    bus.subscribe(Topics.HOTFOLDER_DELIVERED, _on_hotfolder_delivered)

    log.info("handlers.registered", topic_count=len(all_topics))
