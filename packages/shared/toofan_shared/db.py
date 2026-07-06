"""SQLAlchemy declarative base and async session factory.

All microservices import `Base` and `get_session` from here to share
the same metadata and connection pool configuration.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, declared_attr


class Base(DeclarativeBase):
    """Common declarative base. Table names are derived from class name."""

    @declared_attr.directive
    def __tablename__(cls) -> str:  # type: ignore[override]
        # CamelCase -> snake_case
        name = cls.__name__
        out = [name[0].lower()]
        for ch in name[1:]:
            out.append("_" + ch.lower() if ch.isupper() else ch)
        return "".join(out)


_engine: dict[str, "async_sessionmaker[AsyncSession]"] = {}


def init_engine(database_url: str, *, echo: bool = False) -> "async_sessionmaker[AsyncSession]":
    """Initialise the async engine + session factory. Idempotent per URL."""
    if database_url in _engine:
        return _engine[database_url]

    engine = create_async_engine(
        database_url,
        echo=echo,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    _engine[database_url] = factory
    return factory


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency that yields an `AsyncSession`."""
    from toofan_shared.config import get_settings

    factory = init_engine(get_settings().database_url)
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@asynccontextmanager
async def session_scope() -> AsyncIterator[AsyncSession]:
    """Standalone async session for use outside FastAPI (agents, workers)."""
    from toofan_shared.config import get_settings

    factory = init_engine(get_settings().database_url)
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
