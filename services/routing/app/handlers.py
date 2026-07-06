"""Event handlers for the Routing Service."""
from __future__ import annotations

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger

log = get_logger(__name__)


async def on_pdf_exported(event: Event) -> None:
    """When a PDF is exported, deliver it to the hotfolder."""
    payload = event.payload
    pdf_path = payload.get("pdf_path")
    page_id = payload.get("page_id")
    if not pdf_path or not page_id:
        log.warning("handler.pdf_exported.missing_fields", payload=payload)
        return

    log.info("handler.pdf_exported.received", page_id=page_id, pdf_path=pdf_path)
    # In production: fetch edition_name + page_number from DB and call HotfolderService


def register_handlers() -> None:
    bus = get_event_bus()
    bus.subscribe(Topics.PDF_EXPORTED, on_pdf_exported)
    log.info("handlers.registered", topics=[Topics.PDF_EXPORTED])
