"""Page Editor Service (M4) - with SSE + event handlers."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import pages, components, locks, sse, health
from app.handlers import register_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("page-editor")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    register_handlers()
    log.info("service.starting", service="page-editor")
    yield
    await bus.stop()
    log.info("service.stopping", service="page-editor")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Page Editor (M4)",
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
    app.include_router(pages.router, prefix="/api/v1/pages", tags=["pages"])
    app.include_router(components.router, prefix="/api/v1/pages/{page_id}/components", tags=["components"])
    app.include_router(locks.router, prefix="/api/v1/pages/{page_id}/lock", tags=["locks"])
    app.include_router(sse.router, prefix="/api/v1/pages", tags=["sse"])
    return app


app = create_app()
