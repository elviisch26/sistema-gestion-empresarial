"""Repository for User model — extends BaseRepository with search/filter."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth.models import User
from app.roles.models import Role, users_roles
from app.shared.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User CRUD with search and role filtering."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by email."""
        stmt = select(User).where(User.email == email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        """Fetch a user by username."""
        stmt = select(User).where(User.username == username)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_roles(self, user_id: uuid.UUID) -> User | None:
        """Fetch user eagerly loaded with roles."""
        stmt = (
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_roles_permissions(self, user_id: uuid.UUID) -> User | None:
        """Fetch user eagerly loaded with roles and their nested permissions."""
        stmt = (
            select(User)
            .options(selectinload(User.roles).selectinload(Role.permissions))
            .where(User.id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(
        self,
        query: str | None = None,
        activo: bool | None = None,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[User], int]:
        """Search users with optional filters.

        Returns (items, total_count).
        """
        base_stmt = select(User)

        filters = []
        if query:
            like_pattern = f"%{query}%"
            filters.append(
                or_(
                    User.nombre.ilike(like_pattern),
                    User.apellido.ilike(like_pattern),
                    User.email.ilike(like_pattern),
                    User.username.ilike(like_pattern),
                )
            )
        if activo is not None:
            filters.append(User.activo == activo)
        if sucursal_id is not None:
            filters.append(User.sucursal_id == sucursal_id)

        if filters:
            base_stmt = base_stmt.where(*filters)

        # Count
        count_stmt = base_stmt.with_only_columns(User.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.scalars().all())

        # Paginated results
        stmt = base_stmt.order_by(User.apellido, User.nombre).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def sync_roles(
        self, user_id: uuid.UUID, role_ids: list[uuid.UUID]
    ) -> None:
        """Replace all role assignments for a user."""
        from sqlalchemy import delete

        await self.session.execute(
            delete(users_roles).where(users_roles.c.user_id == user_id)
        )
        for rid in role_ids:
            await self.session.execute(
                users_roles.insert().values(user_id=user_id, role_id=rid)
            )
        await self.session.flush()
