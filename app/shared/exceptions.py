"""Custom application exceptions with HTTP status codes."""

from __future__ import annotations


class AppException(Exception):
    """Base application exception."""

    status_code: int = 500
    detail: str = "Internal server error"
    error_code: str | None = None

    def __init__(
        self,
        detail: str | None = None,
        error_code: str | None = None,
    ) -> None:
        if detail is not None:
            self.detail = detail
        if error_code is not None:
            self.error_code = error_code
        super().__init__(self.detail)


class NotFound(AppException):
    """Resource not found (404)."""

    status_code: int = 404
    detail: str = "Resource not found"
    error_code: str = "NOT_FOUND"


class Unauthorized(AppException):
    """Missing or invalid authentication (401)."""

    status_code: int = 401
    detail: str = "Not authenticated"
    error_code: str = "UNAUTHORIZED"


class Forbidden(AppException):
    """Insufficient permissions (403)."""

    status_code: int = 403
    detail: str = "Forbidden"
    error_code: str = "FORBIDDEN"


class Conflict(AppException):
    """Resource conflict / duplicate (409)."""

    status_code: int = 409
    detail: str = "Resource conflict"
    error_code: str = "CONFLICT"


class BadRequest(AppException):
    """Bad request (400)."""

    status_code: int = 400
    detail: str = "Bad request"
    error_code: str = "BAD_REQUEST"


class ValidationError(AppException):
    """Validation error (422) — complements Pydantic validation."""

    status_code: int = 422
    detail: str = "Validation error"
    error_code: str = "VALIDATION_ERROR"
