"""Routing & Hotfolder Service (M6).

Delivers finalised PDFs to the CTP/GMG press hotfolder via SMB/NFS.
Also handles digital publishing webhooks (website, e-paper, social).
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import delivery, digital, health
from app.handlers import register_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("routing")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    register_handlers()
    log.info("service.starting", service="routing")
    yield
    await bus.stop()
    log.info("service.stopping", service="routing")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Routing (M6)",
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
    app.include_router(delivery.router, prefix="/api/v1/delivery", tags=["delivery"])
    app.include_router(digital.router, prefix="/api/v1/digital", tags=["digital"])
    return app


app = create_app()
