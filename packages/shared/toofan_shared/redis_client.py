"""Async Redis client + distributed lock primitive.

Falls back to an in-memory dict when Redis is not available (dev mode).
This keeps the page-editor working locally without requiring a Redis server.
"""
from __future__ import annotations

import asyncio
import time
import uuid
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from typing import Any

try:
    import redis.asyncio as redis  # type: ignore
    _REDIS_AVAILABLE = True
except ImportError:
    _REDIS_AVAILABLE = False

from toofan_shared.config import get_settings
from toofan_shared.logging import get_logger

log = get_logger(__name__)

_client: Any = None
_client_init_failed = False


# In-memory fallback (used when Redis is unavailable)
_memory_store: dict[str, str] = {}
_memory_locks: dict[str, tuple[str, float]] = {}  # key -> (value, expires_at)


async def get_redis() -> Any:
    """Returns the Redis client, or None if Redis is unavailable."""
    global _client, _client_init_failed
    if _client_init_failed:
        return None
    if _client is not None:
        return _client
    if not _REDIS_AVAILABLE:
        _client_init_failed = True
        return None

    settings = get_settings()
    try:
        c = redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            health_check_interval=30,
            socket_connect_timeout=2.0,
            socket_timeout=2.0,
        )
        await c.ping()
        _client = c
        log.info("redis.connected", url=settings.redis_url)
        return _client
    except Exception as e:
        log.warning("redis.unavailable", error=str(e), fallback="in-memory")
        _client_init_failed = True
        return None


class PageLockAcquisitionError(Exception):
    """Raised when a page lock cannot be acquired."""

    def __init__(self, page_id: str, current_owner: str | None):
        self.page_id = page_id
        self.current_owner = current_owner
        super().__init__(f"Page {page_id} is locked by {current_owner or 'unknown'}")


async def acquire_page_lock(page_id: str, editor_id: str, ttl_seconds: int = 300) -> str:
    """Acquire an exclusive lock on a page. Returns the lock token."""
    token = str(uuid.uuid4())
    key = f"page_lock:{page_id}"
    value = f"{editor_id}:{token}"

    r = await get_redis()
    if r is not None:
        acquired = await r.set(key, value, nx=True, ex=ttl_seconds)
        if not acquired:
            current = await r.get(key)
            owner = current.split(":")[0] if current else None
            raise PageLockAcquisitionError(page_id, owner)
        return token

    # In-memory fallback
    now = time.time()
    # Expire stale locks
    if key in _memory_locks and _memory_locks[key][1] < now:
        del _memory_locks[key]
    if key in _memory_locks:
        current_value = _memory_locks[key][0]
        owner = current_value.split(":")[0]
        raise PageLockAcquisitionError(page_id, owner)
    _memory_locks[key] = (value, now + ttl_seconds)
    return token


async def release_page_lock(page_id: str, editor_id: str, token: str) -> bool:
    """Release a page lock. Only succeeds if the caller owns it."""
    key = f"page_lock:{page_id}"
    expected = f"{editor_id}:{token}"

    r = await get_redis()
    if r is not None:
        script = """
        if redis.call('get', KEYS[1]) == ARGV[1] then
            return redis.call('del', KEYS[1])
        else
            return 0
        end
        """
        result = await r.eval(script, 1, key, expected)
        return bool(result)

    # In-memory
    if key in _memory_locks and _memory_locks[key][0] == expected:
        del _memory_locks[key]
        return True
    return False


async def renew_page_lock(page_id: str, editor_id: str, token: str, ttl_seconds: int = 300) -> bool:
    """Extend the TTL on a held lock."""
    key = f"page_lock:{page_id}"
    expected = f"{editor_id}:{token}"

    r = await get_redis()
    if r is not None:
        script = """
        if redis.call('get', KEYS[1]) == ARGV[1] then
            return redis.call('expire', KEYS[1], ARGV[2])
        else
            return 0
        end
        """
        result = await r.eval(script, 1, key, expected, str(ttl_seconds))
        return bool(result)

    # In-memory
    if key in _memory_locks and _memory_locks[key][0] == expected:
        _memory_locks[key] = (expected, time.time() + ttl_seconds)
        return True
    return False


async def cache_get(key: str) -> Any | None:
    r = await get_redis()
    if r is not None:
        return await r.get(key)
    return _memory_store.get(key)


async def cache_set(key: str, value: str, ttl_seconds: int = 60) -> None:
    r = await get_redis()
    if r is not None:
        await r.set(key, value, ex=ttl_seconds)
    else:
        _memory_store[key] = value
        # Schedule expiry (best-effort)
        asyncio.get_event_loop().call_later(ttl_seconds, _memory_store.pop, key, None)


async def cache_delete(pattern: str) -> int:
    r = await get_redis()
    if r is not None:
        keys = []
        async for k in r.scan_iter(match=pattern, count=100):
            keys.append(k)
        if keys:
            return await r.delete(*keys)
        return 0
    # In-memory: simple glob match
    import fnmatch
    keys_to_del = [k for k in _memory_store if fnmatch.fnmatch(k, pattern)]
    for k in keys_to_del:
        del _memory_store[k]
    return len(keys_to_del)
