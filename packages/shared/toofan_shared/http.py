"""HTTP utilities — shared FastAPI exception handler and middleware."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from toofan_shared.exceptions import ToofanError


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ToofanError)
    async def toofan_error_handler(request: Request, exc: ToofanError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
        )
