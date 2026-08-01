"""Router for Role and Permission management endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_permission
from app.roles.schemas import (
    PermissionMatrixItem,
    PermissionResponse,
    RoleCreate,
    RoleResponse,
    RoleUpdate,
    PermissionMatrixSync,
)
from app.roles.service import RoleService
from app.shared.schemas import MessageResponse, PaginatedResponse

router = APIRouter()


@router.get("/permisos", response_model=list[PermissionResponse])
async def list_permissions(
    _: dict = Depends(require_permission("roles.list")),
    db: AsyncSession = Depends(get_db),
):
    """List all permissions (codenames) in the system."""
    service = RoleService(db)
    perms = await service.list_permissions()
    return [PermissionResponse.model_validate(p) for p in perms]


@router.get("/permisos/agrupados")
async def list_permissions_grouped(
    _: dict = Depends(require_permission("roles.list")),
    db: AsyncSession = Depends(get_db),
):
    """List all permissions grouped by module (for matrix UI)."""
    service = RoleService(db)
    grouped = await service.list_permissions_grouped()
    return [
        PermissionMatrixItem(
            modulo=mod,
            permissions=[PermissionResponse.model_validate(p) for p in perms],
        )
        for mod, perms in grouped.items()
    ]


@router.get("", response_model=list[RoleResponse])
async def list_roles(
    _: dict = Depends(require_permission("roles.list")),
    db: AsyncSession = Depends(get_db),
):
    """List all roles with their permissions."""
    service = RoleService(db)
    roles = await service.list_roles()
    return [RoleResponse.model_validate(r) for r in roles]


@router.post("", response_model=RoleResponse, status_code=201)
async def create_role(
    body: RoleCreate,
    _: dict = Depends(require_permission("roles.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new role with optional permission assignments."""
    service = RoleService(db)
    role = await service.create_role(
        nombre=body.nombre,
        descripcion=body.descripcion,
        permission_ids=body.permission_ids,
    )
    return RoleResponse.model_validate(role)


@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: uuid.UUID,
    _: dict = Depends(require_permission("roles.read")),
    db: AsyncSession = Depends(get_db),
):
    """Get a single role with its permissions."""
    service = RoleService(db)
    role = await service.get_role(role_id)
    return RoleResponse.model_validate(role)


@router.put("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: uuid.UUID,
    body: RoleUpdate,
    _: dict = Depends(require_permission("roles.update")),
    db: AsyncSession = Depends(get_db),
):
    """Update role name or description."""
    service = RoleService(db)
    role = await service.update_role(
        role_id=role_id, nombre=body.nombre, descripcion=body.descripcion
    )
    return RoleResponse.model_validate(role)


@router.delete("/{role_id}", response_model=MessageResponse)
async def delete_role(
    role_id: uuid.UUID,
    _: dict = Depends(require_permission("roles.delete")),
    db: AsyncSession = Depends(get_db),
):
    """Delete a role."""
    service = RoleService(db)
    await service.delete_role(role_id)
    return MessageResponse(message="Role deleted successfully")


@router.put("/{role_id}/permissions", response_model=RoleResponse)
async def sync_role_permissions(
    role_id: uuid.UUID,
    body: PermissionMatrixSync,
    _: dict = Depends(require_permission("roles.update")),
    db: AsyncSession = Depends(get_db),
):
    """Replace all permissions for a role (sync matrix)."""
    service = RoleService(db)
    role = await service.sync_permissions(role_id, body.permission_ids)
    return RoleResponse.model_validate(role)
