"""Pydantic schemas for Role and Permission models."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


# ── Permission ──────────────────────────────────────────────────────


class PermissionResponse(BaseModel):
    id: uuid.UUID
    codename: str
    nombre: str
    descripcion: str | None = None
    modulo: str

    model_config = {"from_attributes": True}


class PermissionCreate(BaseModel):
    codename: str = Field(..., min_length=1, max_length=100)
    nombre: str = Field(..., min_length=1, max_length=150)
    descripcion: str | None = None
    modulo: str = "general"


# ── Role ────────────────────────────────────────────────────────────


class RoleCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    descripcion: str | None = None
    permission_ids: list[uuid.UUID] = []


class RoleUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=100)
    descripcion: str | None = None


class RoleResponse(BaseModel):
    id: uuid.UUID
    nombre: str
    descripcion: str | None = None
    permissions: list[PermissionResponse] = []

    model_config = {"from_attributes": True}


# ── Permission Matrix ───────────────────────────────────────────────


class PermissionMatrixSync(BaseModel):
    """Sync the full permission matrix for a role (replaces all assigned permissions)."""

    permission_ids: list[uuid.UUID] = Field(..., description="Full list of permission IDs to assign")


class PermissionMatrixItem(BaseModel):
    """Grouped permission by module for matrix UI."""

    modulo: str
    permissions: list[PermissionResponse]
