"""Service layer for Role and Permission management."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.roles.models import Permission, Role
from app.roles.repository import PermissionRepository, RoleRepository
from app.shared.exceptions import Conflict, NotFound


class RoleService:
    """Role CRUD + permission matrix sync."""

    def __init__(self, db: AsyncSession) -> None:
        self.role_repo = RoleRepository(db)
        self.perm_repo = PermissionRepository(db)

    async def create_role(
        self, nombre: str, descripcion: str | None, permission_ids: list[uuid.UUID] | None = None
    ) -> Role:
        """Create a new role with optional permission assignments."""
        existing = await self.role_repo.get_by_nombre(nombre)
        if existing:
            raise Conflict(detail=f"Role '{nombre}' already exists")

        role = Role(nombre=nombre, descripcion=descripcion)
        await self.role_repo.save(role)

        if permission_ids:
            await self.role_repo.sync_permissions(role.id, permission_ids)

        return await self.role_repo.get_with_permissions(role.id)

    async def get_role(self, role_id: uuid.UUID) -> Role:
        """Get a single role by ID with permissions."""
        role = await self.role_repo.get_with_permissions(role_id)
        if not role:
            raise NotFound(detail=f"Role {role_id} not found")
        return role

    async def list_roles(self) -> Sequence[Role]:
        """List all roles with their permissions."""
        return await self.role_repo.list_all()

    async def update_role(
        self, role_id: uuid.UUID, nombre: str | None, descripcion: str | None
    ) -> Role:
        """Update role metadata."""
        role = await self.role_repo.get(role_id)
        if not role:
            raise NotFound(detail=f"Role {role_id} not found")

        if nombre is not None:
            existing = await self.role_repo.get_by_nombre(nombre)
            if existing and existing.id != role_id:
                raise Conflict(detail=f"Role '{nombre}' already exists")
            role.nombre = nombre
        if descripcion is not None:
            role.descripcion = descripcion

        await self.role_repo.session.flush()
        return await self.role_repo.get_with_permissions(role.id)

    async def delete_role(self, role_id: uuid.UUID) -> None:
        """Delete a role."""
        role = await self.role_repo.get(role_id)
        if not role:
            raise NotFound(detail=f"Role {role_id} not found")
        await self.role_repo.delete(role)

    async def sync_permissions(
        self, role_id: uuid.UUID, permission_ids: list[uuid.UUID]
    ) -> Role:
        """Replace all permissions for a role with the given list."""
        role = await self.role_repo.get(role_id)
        if not role:
            raise NotFound(detail=f"Role {role_id} not found")

        await self.role_repo.sync_permissions(role_id, permission_ids)
        # Re-fetch the role to get fresh permissions after sync
        await self.role_repo.session.refresh(role)
        return await self.role_repo.get_with_permissions(role.id)

    async def list_permissions(self) -> Sequence[Permission]:
        """List all permissions ordered by module/codename."""
        return await self.perm_repo.list_all()

    async def list_permissions_grouped(self) -> dict[str, list[Permission]]:
        """List all permissions grouped by module."""
        return await self.perm_repo.list_grouped()
