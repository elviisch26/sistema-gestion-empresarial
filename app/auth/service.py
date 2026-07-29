"""Auth service: authenticate, token management, password change."""

from __future__ import annotations

from uuid import UUID

from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.shared.exceptions import Conflict, Forbidden, NotFound, Unauthorized


async def authenticate_user(
    db: AsyncSession, email: str, password: str
) -> User:
    """Validate credentials and return the user.

    Raises ``Unauthorized`` on failure.
    """
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None or not verify_password(password, user.hashed_password):
        raise Unauthorized(detail="Invalid email or password")
    if not user.activo:
        raise Forbidden(detail="User account is inactive")

    return user


async def create_tokens(user: User) -> dict:
    """Generate access + refresh tokens for the given user."""
    subject = str(user.id)
    return {
        "access_token": create_access_token(subject),
        "refresh_token": create_refresh_token(subject),
    }


async def verify_refresh_token(db: AsyncSession, refresh_token: str) -> dict:
    """Validate a refresh token and return a new token pair.

    Raises ``Unauthorized`` if the token is invalid or expired.
    """
    try:
        payload = decode_token(refresh_token)
    except JWTError:
        raise Unauthorized(detail="Invalid or expired refresh token")

    if payload.get("type") != "refresh":
        raise Unauthorized(detail="Invalid token type")

    sub = payload.get("sub")
    if sub is None:
        raise Unauthorized(detail="Invalid token payload")

    # Verify user still exists and is active
    stmt = select(User).where(User.id == UUID(sub))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None or not user.activo:
        raise Unauthorized(detail="User not found or inactive")

    return await create_tokens(user)


async def change_password(
    db: AsyncSession,
    user_id: str,
    current_password: str,
    new_password: str,
) -> None:
    """Change the user's password after verifying the current one.

    Raises ``Forbidden`` if the current password is wrong.
    """
    stmt = select(User).where(User.id == UUID(user_id))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise NotFound(detail="User not found")

    if not verify_password(current_password, user.hashed_password):
        raise Forbidden(detail="Current password is incorrect")

    user.hashed_password = hash_password(new_password)
    await db.flush()
