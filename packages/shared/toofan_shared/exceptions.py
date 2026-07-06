"""Common exception hierarchy used across all microservices."""
from __future__ import annotations


class ToofanError(Exception):
    """Base for all Toofan Express errors."""
    status_code: int = 500
    error_code: str = "toofan.error"

    def __init__(self, message: str, *, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(ToofanError):
    status_code = 404
    error_code = "toofan.not_found"


class ConflictError(ToofanError):
    status_code = 409
    error_code = "toofan.conflict"


class ValidationError(ToofanError):
    status_code = 422
    error_code = "toofan.validation_error"


class AuthenticationError(ToofanError):
    status_code = 401
    error_code = "toofan.authentication_failed"


class AuthorizationError(ToofanError):
    status_code = 403
    error_code = "toofan.authorization_failed"


class RateLimitError(ToofanError):
    status_code = 429
    error_code = "toofan.rate_limited"


class ExternalServiceError(ToofanError):
    status_code = 502
    error_code = "toofan.external_service_error"


class PreflightError(ToofanError):
    status_code = 422
    error_code = "toofan.preflight_failed"


class SolverError(ToofanError):
    status_code = 500
    error_code = "toofan.solver_error"
