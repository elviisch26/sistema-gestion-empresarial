"""Pydantic schemas for Inventario (stock) management."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class StockResponse(BaseModel):
    """Stock record for a product in a branch."""

    id: uuid.UUID
    producto_id: uuid.UUID
    producto_nombre: str | None = None
    producto_sku: str | None = None
    sucursal_id: uuid.UUID
    sucursal_nombre: str | None = None
    cantidad: int
    stock_minimo: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AjusteRequest(BaseModel):
    """Manual stock adjustment payload."""

    producto_id: uuid.UUID
    sucursal_id: uuid.UUID
    cantidad: int = Field(..., description="Positive to add, negative to remove")
    motivo: str | None = Field(None, max_length=200)


class MovimientoResponse(BaseModel):
    """Stock movement history entry."""

    id: uuid.UUID
    producto_id: uuid.UUID
    producto_nombre: str | None = None
    producto_sku: str | None = None
    sucursal_id: uuid.UUID
    sucursal_nombre: str | None = None
    tipo: str
    cantidad: int
    stock_resultante: int | None = None
    referencia_id: str | None = None
    referencia_tipo: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
