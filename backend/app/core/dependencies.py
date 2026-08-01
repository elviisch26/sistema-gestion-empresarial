"""FastAPI dependencies: current user extraction and RBAC guards."""

from __future__ import annotations

from uuid import UUID

from fastapi import Depends, Header
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.shared.exceptions import Forbidden, Unauthorized

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False,
)


async def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    authorization: str | None = Header(None, include_in_schema=False),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Resolve the current authenticated user from a JWT.

    Returns a dict with ``id``, ``email``, ``activo``, ``username``, ``nombre``, ``apellido``.
    Raises ``Unauthorized`` (401) if the token is missing or invalid.
    """
    # Resolve token from header or cookie/Authorization
    raw_token = token
    if not raw_token and authorization:
        scheme, _, value = authorization.partition(" ")
        if scheme.lower() == "bearer":
            raw_token = value

    if not raw_token:
        raise Unauthorized(detail="Token required")

    try:
        payload = decode_token(raw_token)
        sub = payload.get("sub")
        if sub is None or payload.get("type") != "access":
            raise Unauthorized(detail="Invalid token type")
    except JWTError:
        raise Unauthorized(detail="Invalid or expired token")

    # Fetch user from DB
    from app.auth.models import User  # avoid circular import at module level

    stmt = select(User).where(User.id == UUID(sub))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None or not user.activo:
        raise Unauthorized(detail="User not found or inactive")

    return {
        "id": str(user.id),
        "email": user.email,
        "username": user.username,
        "nombre": user.nombre,
        "apellido": user.apellido,
        "activo": user.activo,
    }


def require_permission(permission_codename: str):
    """RBAC guard — returns a dependency that checks a specific permission.

    Queries the real roles → permissions mapping at runtime::

        @router.get("/users")
        async def list_users(
            _: dict = Depends(require_permission("usuarios.list")),
        ):
            ...

    Raises ``Forbidden`` (403) if the user lacks the required permission.
    """

    async def _check(
        current_user: dict = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> dict:
        user_id = current_user["id"]

        # Query: does this user have ANY role with the given permission?
        # JOIN: users_roles → roles_permissions → permissions
        stmt = text(
            """
            SELECT 1 FROM users_roles ur
            JOIN roles_permissions rp ON rp.role_id = ur.role_id
            JOIN permissions p ON p.id = rp.permission_id
            WHERE ur.user_id = :uid AND p.codename = :codename
            LIMIT 1
            """
        )
        result = await db.execute(stmt, {"uid": user_id, "codename": permission_codename})
        if result.scalar() is None:
            raise Forbidden(detail=f"Missing permission: {permission_codename}")

        return current_user

    return _check
