"""Layout Engine Service (M3).

Runs OR-Tools constraint solver to pack stories, images, and ads onto a
page without overlap. Falls back to a first-fit-decreasing heuristic if
the solver times out or returns infeasible.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import layout, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("layout-engine")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    log.info("service.starting", service="layout-engine")
    yield
    await bus.stop()
    log.info("service.stopping", service="layout-engine")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Layout Engine (M3)",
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
    app.include_router(layout.router, prefix="/api/v1/layout", tags=["layout"])
    return app


app = create_app()
