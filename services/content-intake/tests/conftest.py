"""Pytest fixtures — in-memory SQLite + mocked event bus."""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession

from toofan_shared.db import Base, init_engine
from toofan_shared import config as _config


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def _get_session() -> AsyncIterator[AsyncSession]:
        async with factory() as s:
            yield s
            await s.commit()

    monkeypatch.setattr("toofan_shared.db.get_session", _get_session)
    monkeypatch.setattr(_config, "get_settings", lambda: type("S", (), {
        "database_url": "sqlite+aiosqlite:///:memory:",
        "cors_origins": ["*"],
        "is_production": False,
        "environment": "test",
        "log_level": "WARNING",
        "service_name": "content-intake-test",
    })())
    yield
    await engine.dispose()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    from app.main import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
