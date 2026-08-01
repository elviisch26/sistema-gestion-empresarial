"""Shared Pydantic schemas for paginated responses and error payloads."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response envelope."""

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class ErrorResponse(BaseModel):
    """Standard error response body."""

    detail: str
    error_code: str | None = None
    errors: dict[str, Any] | None = None


class MessageResponse(BaseModel):
    """Simple message response."""

    message: str
