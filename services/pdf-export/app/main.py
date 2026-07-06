"""PDF & Quark Export Service (M5).

Generates print-ready PDF/X-1a:2003 files from layout JSON using Paged.js
+ Puppeteer (or WeasyPrint fallback). Also exports Quark-compatible XML.

All output goes through a preflight validation engine that enforces the
hardcoded print specs from PPSS (Physical Print Specification Sheet).
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import export, preflight, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("pdf-export")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    log.info("service.starting", service="pdf-export")
    yield
    await bus.stop()
    log.info("service.stopping", service="pdf-export")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - PDF Export (M5)",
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
    app.include_router(export.router, prefix="/api/v1/export", tags=["export"])
    app.include_router(preflight.router, prefix="/api/v1/preflight", tags=["preflight"])
    return app


app = create_app()
