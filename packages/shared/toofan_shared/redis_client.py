"""Async Redis client + distributed lock primitive.

The distributed lock is used by the Page Editor (M4) to ensure only one
editor can modify a page at a time. Locks auto-expire after 5 minutes of
inactivity to prevent deadlocks if a client crashes.
"""
from __future__ import annotations

import asyncio
import uuid
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from typing import Any

import redis.asyncio as redis

from toofan_shared.config import get_settings


_client: redis.Redis | None = None


async def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        settings = get_settings()
        _client = redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            health_check_interval=30,
        )
    return _client


class PageLockAcquisitionError(Exception):
    """Raised when a page lock cannot be acquired."""

    def __init__(self, page_id: str, current_owner: str | None):
        self.page_id = page_id
        self.current_owner = current_owner
        super().__init__(
            f"Page {page_id} is locked by {current_owner or 'unknown'}"
        )


async def acquire_page_lock(page_id: str, editor_id: str, ttl_seconds: int = 300) -> str:
    """Acquire an exclusive lock on a page. Returns the lock token.

    Uses a token-based release to prevent accidental release by a different
    client (the classic Redis SET NX + token check pattern).
    """
    r = await get_redis()
    token = str(uuid.uuid4())
    key = f"page_lock:{page_id}"
    acquired = await r.set(key, f"{editor_id}:{token}", nx=True, ex=ttl_seconds)
    if not acquired:
        current = await r.get(key)
        owner = current.split(":")[0] if current else None
        raise PageLockAcquisitionError(page_id, owner)

    # Background renewal task would go here in production
    return token


async def release_page_lock(page_id: str, editor_id: str, token: str) -> bool:
    """Release a page lock. Only succeeds if the caller owns it."""
    r = await get_redis()
    key = f"page_lock:{page_id}"
    expected = f"{editor_id}:{token}"

    # Lua script for atomic check-and-delete
    script = """
    if redis.call('get', KEYS[1]) == ARGV[1] then
        return redis.call('del', KEYS[1])
    else
        return 0
    end
    """
    result = await r.eval(script, 1, key, expected)
    return bool(result)


async def renew_page_lock(page_id: str, editor_id: str, token: str, ttl_seconds: int = 300) -> bool:
    """Extend the TTL on a held lock. Returns False if lock was lost."""
    r = await get_redis()
    key = f"page_lock:{page_id}"
    expected = f"{editor_id}:{token}"
    script = """
    if redis.call('get', KEYS[1]) == ARGV[1] then
        return redis.call('expire', KEYS[1], ARGV[2])
    else
        return 0
    end
    """
    result = await r.eval(script, 1, key, expected, str(ttl_seconds))
    return bool(result)


async def cache_get(key: str) -> Any | None:
    r = await get_redis()
    return await r.get(key)


async def cache_set(key: str, value: str, ttl_seconds: int = 60) -> None:
    r = await get_redis()
    await r.set(key, value, ex=ttl_seconds)


async def cache_delete(pattern: str) -> int:
    r = await get_redis()
    keys = []
    async for k in r.scan_iter(match=pattern, count=100):
        keys.append(k)
    if keys:
        return await r.delete(*keys)
    return 0
