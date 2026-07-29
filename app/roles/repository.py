"""Repository for Role and Permission models."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.roles.models import Permission, Role, roles_permissions
from app.shared.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    """Repository for Role CRUD + permission sync."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Role)

    async def get_by_nombre(self, nombre: str) -> Role | None:
        """Fetch a role by its unique name."""
        stmt = select(Role).where(Role.nombre == nombre)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_permissions(self, role_id: uuid.UUID) -> Role | None:
        """Fetch a role eagerly loaded with its permissions."""
        stmt = select(Role).where(Role.id == role_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def sync_permissions(
        self, role_id: uuid.UUID, permission_ids: list[uuid.UUID]
    ) -> None:
        """Replace all permissions for a role with the given list."""
        # Remove existing
        await self.session.execute(
            delete(roles_permissions).where(roles_permissions.c.role_id == role_id)
        )
        # Insert new
        for perm_id in permission_ids:
            await self.session.execute(
                roles_permissions.insert().values(
                    role_id=role_id, permission_id=perm_id
                )
            )
        await self.session.flush()

    async def list_all(self) -> Sequence[Role]:
        """List all roles with their permissions eagerly loaded."""
        stmt = select(Role).order_by(Role.nombre)
        result = await self.session.execute(stmt)
        return result.scalars().all()


class PermissionRepository(BaseRepository[Permission]):
    """Repository for Permission read operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Permission)

    async def get_by_codename(self, codename: str) -> Permission | None:
        """Fetch a permission by codename."""
        stmt = select(Permission).where(Permission.codename == codename)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_grouped(self) -> dict[str, list[Permission]]:
        """List all permissions grouped by module."""
        stmt = select(Permission).order_by(Permission.modulo, Permission.codename)
        result = await self.session.execute(stmt)
        perms = result.scalars().all()
        grouped: dict[str, list[Permission]] = {}
        for p in perms:
            grouped.setdefault(p.modulo, []).append(p)
        return grouped

    async def list_all(self) -> Sequence[Permission]:
        """List all permissions ordered by module and codename."""
        stmt = select(Permission).order_by(Permission.modulo, Permission.codename)
        result = await self.session.execute(stmt)
        return result.scalars().all()
