"""Pydantic schemas for User management."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)
    nombre: str = Field(..., min_length=1, max_length=100)
    apellido: str = Field(..., min_length=1, max_length=100)
    sucursal_id: uuid.UUID | None = None
    role_ids: list[uuid.UUID] = []


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = Field(None, min_length=3, max_length=100)
    nombre: str | None = Field(None, min_length=1, max_length=100)
    apellido: str | None = Field(None, min_length=1, max_length=100)
    sucursal_id: uuid.UUID | None = None
    role_ids: list[uuid.UUID] | None = None


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    username: str
    nombre: str
    apellido: str
    sucursal_id: uuid.UUID | None = None
    activo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserDetailResponse(UserResponse):
    """Extended user response with role info."""

    roles: list[dict] = []  # simplified role info: [{"id": ..., "nombre": ...}]


class PermissionResponse(BaseModel):
    """Granular permission with module info."""

    id: uuid.UUID
    codename: str
    nombre: str
    modulo: str

    model_config = {"from_attributes": True}


class RolePermissionResponse(BaseModel):
    """Role with its nested permissions."""

    id: uuid.UUID
    nombre: str
    permissions: list[PermissionResponse]

    model_config = {"from_attributes": True}


class MeResponse(BaseModel):
    """Authenticated user profile with roles and nested permissions."""

    id: uuid.UUID
    email: str
    username: str
    nombre: str
    apellido: str
    activo: bool
    roles: list[RolePermissionResponse]
