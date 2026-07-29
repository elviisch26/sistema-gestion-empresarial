"""Auth router: login, refresh, and change-password endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.schemas import LoginRequest, PasswordChange, RefreshRequest, TokenResponse
from app.auth.service import (
    authenticate_user,
    change_password,
    create_tokens,
    verify_refresh_token,
)
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.shared.schemas import MessageResponse

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    """Authenticate with email + password, return JWT pair."""
    user = await authenticate_user(db, body.email, body.password)
    tokens = await create_tokens(user)
    return TokenResponse(**tokens)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Exchange a valid refresh token for a new JWT pair."""
    tokens = await verify_refresh_token(db, body.refresh_token)
    return TokenResponse(**tokens)


@router.post("/change-password", response_model=MessageResponse)
async def change_user_password(
    body: PasswordChange,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    """Change the authenticated user's password."""
    await change_password(
        db,
        user_id=current_user["id"],
        current_password=body.current_password,
        new_password=body.new_password,
    )
    return MessageResponse(message="Password changed successfully")
