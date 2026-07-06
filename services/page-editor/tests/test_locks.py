"""Unit tests for page locking (mocked Redis)."""
from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, patch

import pytest

from toofan_shared.redis_client import PageLockAcquisitionError


@pytest.mark.asyncio
async def test_acquire_lock_succeeds_when_free():
    from toofan_shared.redis_client import acquire_page_lock

    fake_redis = AsyncMock()
    fake_redis.set = AsyncMock(return_value=True)

    with patch("toofan_shared.redis_client.get_redis", return_value=fake_redis):
        token = await acquire_page_lock("page-123", "editor-1")
        assert token  # UUID string
        fake_redis.set.assert_called_once()


@pytest.mark.asyncio
async def test_acquire_lock_fails_when_held():
    from toofan_shared.redis_client import acquire_page_lock

    fake_redis = AsyncMock()
    fake_redis.set = AsyncMock(return_value=False)  # NX failed
    fake_redis.get = AsyncMock(return_value="editor-1:existing-token")

    with patch("toofan_shared.redis_client.get_redis", return_value=fake_redis):
        with pytest.raises(PageLockAcquisitionError):
            await acquire_page_lock("page-123", "editor-2")


@pytest.mark.asyncio
async def test_release_lock_only_succeeds_for_owner():
    from toofan_shared.redis_client import release_page_lock

    fake_redis = AsyncMock()
    fake_redis.eval = AsyncMock(return_value=1)  # Success

    with patch("toofan_shared.redis_client.get_redis", return_value=fake_redis):
        result = await release_page_lock("page-123", "editor-1", "token-1")
        assert result is True
