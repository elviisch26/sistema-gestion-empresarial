"""Router for User management endpoints."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_permission
from app.shared.schemas import MessageResponse, PaginatedResponse
from app.users.schemas import UserCreate, UserDetailResponse, UserResponse, UserUpdate
from app.users.service import UserService

router = APIRouter()


@router.get("", response_model=PaginatedResponse[UserResponse])
async def list_users(
    _: dict = Depends(require_permission("usuarios.list")),
    db: AsyncSession = Depends(get_db),
    query: str | None = Query(None, description="Search by name/email/username"),
    activo: bool | None = Query(None),
    sucursal_id: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List/search users with pagination."""
    service = UserService(db)
    items, total = await service.list_users(
        query=query,
        activo=activo,
        sucursal_id=sucursal_id,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[UserResponse](
        items=[UserResponse.model_validate(u) for u in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.post("", response_model=UserDetailResponse, status_code=201)
async def create_user(
    body: UserCreate,
    _: dict = Depends(require_permission("usuarios.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new user with optional role assignment."""
    service = UserService(db)
    user = await service.create_user(
        email=body.email,
        username=body.username,
        password=body.password,
        nombre=body.nombre,
        apellido=body.apellido,
        sucursal_id=body.sucursal_id,
        role_ids=body.role_ids,
    )
    return _to_detail_response(user)


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: uuid.UUID,
    _: dict = Depends(require_permission("usuarios.read")),
    db: AsyncSession = Depends(get_db),
):
    """Get a single user with roles."""
    service = UserService(db)
    user = await service.get_user(user_id)
    return _to_detail_response(user)


@router.put("/{user_id}", response_model=UserDetailResponse)
async def update_user(
    user_id: uuid.UUID,
    body: UserUpdate,
    _: dict = Depends(require_permission("usuarios.update")),
    db: AsyncSession = Depends(get_db),
):
    """Update user fields and optionally sync roles."""
    service = UserService(db)
    user = await service.update_user(
        user_id=user_id,
        email=body.email,
        username=body.username,
        nombre=body.nombre,
        apellido=body.apellido,
        sucursal_id=body.sucursal_id,
        role_ids=body.role_ids,
    )
    return _to_detail_response(user)


@router.delete("/{user_id}", response_model=MessageResponse)
async def deactivate_user(
    user_id: uuid.UUID,
    current_user: dict = Depends(get_current_user),
    _: dict = Depends(require_permission("usuarios.delete")),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate a user (soft-delete). Cannot deactivate yourself."""
    service = UserService(db)
    await service.deactivate_user(user_id, current_user["id"])
    return MessageResponse(message="User deactivated successfully")


@router.post("/{user_id}/reactivar", response_model=UserDetailResponse)
async def reactivate_user(
    user_id: uuid.UUID,
    _: dict = Depends(require_permission("usuarios.update")),
    db: AsyncSession = Depends(get_db),
):
    """Reactivate a deactivated user."""
    service = UserService(db)
    user = await service.activate_user(user_id)
    return _to_detail_response(user)


def _to_detail_response(user) -> UserDetailResponse:
    """Convert User ORM to UserDetailResponse."""
    roles_data = [
        {"id": str(r.id), "nombre": r.nombre}
        for r in getattr(user, "roles", [])
    ]
    return UserDetailResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        nombre=user.nombre,
        apellido=user.apellido,
        sucursal_id=user.sucursal_id,
        activo=user.activo,
        created_at=user.created_at,
        updated_at=user.updated_at,
        roles=roles_data,
    )
