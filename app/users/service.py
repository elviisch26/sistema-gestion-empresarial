"""Service layer for User management — CRUD + activate/deactivate."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.core.security import hash_password
from app.roles.repository import RoleRepository
from app.shared.exceptions import Conflict, NotFound
from app.users.repository import UserRepository


class UserService:
    """User CRUD with role assignment and activation control."""

    def __init__(self, db: AsyncSession) -> None:
        self.user_repo = UserRepository(db)
        self.role_repo = RoleRepository(db)

    async def create_user(
        self,
        email: str,
        username: str,
        password: str,
        nombre: str,
        apellido: str,
        sucursal_id: uuid.UUID | None = None,
        role_ids: list[uuid.UUID] | None = None,
    ) -> User:
        """Create a new user with optional role assignment."""
        # Check uniqueness
        existing_email = await self.user_repo.get_by_email(email)
        if existing_email:
            raise Conflict(detail="Email already registered")

        existing_username = await self.user_repo.get_by_username(username)
        if existing_username:
            raise Conflict(detail="Username already taken")

        user = User(
            email=email,
            username=username,
            hashed_password=hash_password(password),
            nombre=nombre,
            apellido=apellido,
            sucursal_id=sucursal_id,
        )
        await self.user_repo.save(user)

        if role_ids:
            await self.user_repo.sync_roles(user.id, role_ids)

        return await self.user_repo.get_with_roles(user.id)

    async def get_user(self, user_id: uuid.UUID) -> User:
        """Get a single user with roles."""
        user = await self.user_repo.get_with_roles(user_id)
        if not user:
            raise NotFound(detail="User not found")
        return user

    async def list_users(
        self,
        query: str | None = None,
        activo: bool | None = None,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[User], int]:
        """List/search users with optional filters."""
        return await self.user_repo.search(
            query=query, activo=activo, sucursal_id=sucursal_id, skip=skip, limit=limit
        )

    async def update_user(
        self,
        user_id: uuid.UUID,
        email: str | None = None,
        username: str | None = None,
        nombre: str | None = None,
        apellido: str | None = None,
        sucursal_id: uuid.UUID | None = None,
        role_ids: list[uuid.UUID] | None = None,
    ) -> User:
        """Update user fields and optionally sync roles."""
        user = await self.user_repo.get(user_id)
        if not user:
            raise NotFound(detail="User not found")

        if email is not None and email != user.email:
            existing = await self.user_repo.get_by_email(email)
            if existing:
                raise Conflict(detail="Email already registered")
            user.email = email
        if username is not None and username != user.username:
            existing = await self.user_repo.get_by_username(username)
            if existing:
                raise Conflict(detail="Username already taken")
            user.username = username
        if nombre is not None:
            user.nombre = nombre
        if apellido is not None:
            user.apellido = apellido
        if sucursal_id is not None:
            user.sucursal_id = sucursal_id

        await self.user_repo.session.flush()

        if role_ids is not None:
            await self.user_repo.sync_roles(user_id, role_ids)

        return await self.user_repo.get_with_roles(user.id)

    async def deactivate_user(self, user_id: uuid.UUID, current_user_id: str) -> User:
        """Deactivate a user (cannot deactivate self)."""
        if str(user_id) == current_user_id:
            raise Conflict(detail="Cannot deactivate yourself")

        user = await self.user_repo.get(user_id)
        if not user:
            raise NotFound(detail="User not found")

        user.activo = False
        await self.user_repo.session.flush()
        return user

    async def activate_user(self, user_id: uuid.UUID) -> User:
        """Reactivate a user."""
        user = await self.user_repo.get(user_id)
        if not user:
            raise NotFound(detail="User not found")

        user.activo = True
        await self.user_repo.session.flush()
        return user
