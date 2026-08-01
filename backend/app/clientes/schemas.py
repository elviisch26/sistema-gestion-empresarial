"""Pydantic schemas for Cliente (Client)."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ClienteCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    email: str | None = Field(None, max_length=255)
    telefono: str | None = Field(None, max_length=50)
    direccion: str | None = Field(None, max_length=300)
    tipo_doc: str = Field(default="DNI", max_length=20)
    num_doc: str = Field(..., max_length=50)
    # Optional in single-sucursal deployments: omitted → resolved to the
    # seeded "Sucursal Principal" server-side (see app.shared.sucursal).
    sucursal_id: uuid.UUID | None = None


class ClienteUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=200)
    email: str | None = Field(None, max_length=255)
    telefono: str | None = Field(None, max_length=50)
    direccion: str | None = Field(None, max_length=300)
    tipo_doc: str | None = Field(None, max_length=20)
    num_doc: str | None = Field(None, max_length=50)


class ClienteResponse(BaseModel):
    id: uuid.UUID
    nombre: str
    email: str | None = None
    telefono: str | None = None
    direccion: str | None = None
    tipo_doc: str
    num_doc: str
    sucursal_id: uuid.UUID
    activo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ClienteDetailResponse(ClienteResponse):
    """Extended client response with sales history count."""

    total_ventas: int = 0
