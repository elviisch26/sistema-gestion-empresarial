"""Pydantic schemas for Categoria and Producto models."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


# ── Categoria ───────────────────────────────────────────────────────


class CategoriaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=150)
    descripcion: str | None = None


class CategoriaUpdate(BaseModel):
    nombre: str | None = Field(None, min_length=1, max_length=150)
    descripcion: str | None = None


class CategoriaResponse(BaseModel):
    id: uuid.UUID
    nombre: str
    descripcion: str | None = None
    activo: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Producto ────────────────────────────────────────────────────────


class ProductoCreate(BaseModel):
    codigo_sku: str = Field(..., min_length=1, max_length=50)
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: str | None = None
    precio: float = Field(..., gt=0)
    iva_porcentaje: float = Field(default=21.00, ge=0, le=100)
    categoria_id: uuid.UUID | None = None


class ProductoUpdate(BaseModel):
    codigo_sku: str | None = Field(None, min_length=1, max_length=50)
    nombre: str | None = Field(None, min_length=1, max_length=200)
    descripcion: str | None = None
    precio: float | None = Field(None, gt=0)
    iva_porcentaje: float | None = Field(None, ge=0, le=100)
    categoria_id: uuid.UUID | None = None


class IVABreakdown(BaseModel):
    """IVA breakdown for a product price."""

    base: float
    iva_amount: float
    total: float
    iva_porcentaje: float


class ProductoResponse(BaseModel):
    id: uuid.UUID
    codigo_sku: str
    nombre: str
    descripcion: str | None = None
    precio: float
    iva_porcentaje: float
    categoria_id: uuid.UUID | None = None
    categoria_nombre: str | None = None
    activo: bool
    created_at: datetime
    iva_breakdown: IVABreakdown | None = None

    model_config = {"from_attributes": True}
