"""Content Intake Service (M1).

Handles story submission by reporters, image upload to S3, and draft
management. Emits `toofan.story.submitted` events when a story is moved
to `submitted` status.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import stories, images, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("content-intake")
    log = get_logger(__name__)
    log.info("service.starting", service="content-intake")
    yield
    log.info("service.stopping", service="content-intake")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express — Content Intake (M1)",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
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
    app.include_router(stories.router, prefix="/api/v1/stories", tags=["stories"])
    app.include_router(images.router, prefix="/api/v1/images", tags=["images"])

    return app


app = create_app()
