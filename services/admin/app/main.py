"""Admin & Security Service (M8).

User management, RBAC, authentication, audit logging, and system
configuration. Issues JWT tokens for all other services to validate.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import auth, users, audit, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("admin")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    log.info("service.starting", service="admin")
    yield
    await bus.stop()
    log.info("service.stopping", service="admin")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Admin (M8)",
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
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
    app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
    app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
    return app


app = create_app()
