"""Auth router: login, refresh, change-password, and current-user endpoints."""

from __future__ import annotations

import uuid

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
from app.shared.exceptions import Unauthorized
from app.shared.schemas import MessageResponse
from app.users.repository import UserRepository
from app.users.schemas import MeResponse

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


@router.get("/me", response_model=MeResponse)
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MeResponse:
    """Return the authenticated user's profile with roles and permissions."""
    user = await UserRepository(db).get_with_roles_permissions(
        uuid.UUID(current_user["id"])
    )
    if user is None:
        raise Unauthorized(detail="User not found")
    return _to_me_response(user)


def _to_me_response(user) -> MeResponse:
    """Convert User ORM to MeResponse with nested permissions."""
    roles_data = [
        {
            "id": r.id,
            "nombre": r.nombre,
            "permissions": [
                {
                    "id": p.id,
                    "codename": p.codename,
                    "nombre": p.nombre,
                    "modulo": p.modulo,
                }
                for p in getattr(r, "permissions", [])
            ],
        }
        for r in getattr(user, "roles", [])
    ]
    return MeResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        nombre=user.nombre,
        apellido=user.apellido,
        activo=user.activo,
        roles=roles_data,
    )
