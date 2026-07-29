"""Pydantic schemas for the auth module."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Login credentials."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    """JWT access + refresh token pair."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Refresh token request body."""

    refresh_token: str


class PasswordChange(BaseModel):
    """Change-password request body."""

    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6)
