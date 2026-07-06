"""Editorial Palette Service (M2).

Lists submitted stories, computes priority scores via the rules engine,
and exposes assignment endpoints for desk editors.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import palette, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("editorial-palette")
    log = get_logger(__name__)
    log.info("service.starting", service="editorial-palette")
    yield
    log.info("service.stopping", service="editorial-palette")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express — Editorial Palette (M2)",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(health.router, prefix="/health", tags=["health"])
    app.include_router(palette.router, prefix="/api/v1/palette", tags=["palette"])
    return app


app = create_app()
