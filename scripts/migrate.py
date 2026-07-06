#!/usr/bin/env python3
"""Run database migrations across all services.

In production: `alembic upgrade head` per service.
In dev: create tables directly via SQLAlchemy metadata.
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "packages" / "shared"))

from sqlalchemy.ext.asyncio import create_async_engine
from toofan_shared.db import Base
from toofan_shared.config import get_settings
# Import all models so they're registered with Base.metadata
import toofan_shared.models  # noqa: F401


async def main() -> int:
    settings = get_settings()
    print(f"Creating tables in: {settings.database_url}")
    engine = create_async_engine(settings.database_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully.")
    await engine.dispose()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
