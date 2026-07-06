"""Server-Sent Events endpoint for realtime page updates.

The frontend Page Editor subscribes to /api/v1/pages/{page_id}/events
and receives push notifications whenever another editor modifies the
page (or when the layout engine re-solves it).
"""
from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.redis_client import get_redis

router = APIRouter()
log = get_logger(__name__)

CHANNEL_NAME = "toofan:page_events"


async def _event_stream(page_id: str) -> AsyncIterator[str]:
    """Subscribe to Redis pub/sub for events on this page's channel.

    Falls back to keepalive-only mode when Redis is unavailable (dev mode).
    """
    redis = await get_redis()
    pubsub = None
    channel = f"{CHANNEL_NAME}:{page_id}"

    if redis is not None:
        pubsub = redis.pubsub()
        await pubsub.subscribe(channel)

    log.info("sse.subscribed", channel=channel, redis=redis is not None)
    try:
        # Initial keepalive
        yield ": connected\n\n"

        while True:
            if pubsub is not None:
                msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=15.0)
                if msg is None:
                    yield ": keepalive\n\n"
                    continue
                if msg.get("type") == "message":
                    data = msg["data"]
                    yield f"event: page_update\ndata: {data}\n\n"
            else:
                # No Redis — just keep the connection alive
                await asyncio.sleep(15.0)
                yield ": keepalive\n\n"
    except asyncio.CancelledError:
        log.info("sse.cancelled", channel=channel)
    finally:
        if pubsub is not None:
            try:
                await pubsub.unsubscribe(channel)
                await pubsub.close()
            except Exception:
                pass
        log.info("sse.unsubscribed", channel=channel)


@router.get("/{page_id}/events")
async def page_events(page_id: uuid.UUID):
    """SSE stream of page updates."""
    return StreamingResponse(
        _event_stream(str(page_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


async def broadcast_page_event(page_id: str, event_type: str, payload: dict) -> None:
    """Publish an event to all subscribers of a page's SSE channel."""
    redis = await get_redis()
    if redis is None:
        log.debug("sse.broadcast.skipped", reason="no_redis", event=event_type)
        return
    channel = f"{CHANNEL_NAME}:{page_id}"
    msg = json.dumps({"event": event_type, "payload": payload})
    await redis.publish(channel, msg)
    log.debug("sse.broadcast", channel=channel, event=event_type)
