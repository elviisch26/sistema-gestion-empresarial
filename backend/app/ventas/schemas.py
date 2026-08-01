"""Pydantic schemas for Venta (Sales) management."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field, model_validator


# ── Payment ─────────────────────────────────────────────────────────────────


class PagoCreate(BaseModel):
    """Payment entry within a sale creation request."""

    monto: float = Field(..., gt=0)
    metodo_pago: str = Field(..., min_length=1, max_length=50)


class PagoResponse(BaseModel):
    """Payment record response."""

    id: uuid.UUID
    venta_id: uuid.UUID
    monto: float
    metodo_pago: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Sale Items / Details ────────────────────────────────────────────────────


class DetalleVentaCreate(BaseModel):
    """Line item within a sale creation request."""

    producto_id: uuid.UUID
    cantidad: int = Field(..., gt=0)
    precio_unitario: float = Field(..., gt=0)
    iva_porcentaje: float = Field(default=21.00, ge=0, le=100)


class DetalleVentaResponse(BaseModel):
    """Line item response with IVA breakdown."""

    id: uuid.UUID
    venta_id: uuid.UUID
    producto_id: uuid.UUID
    producto_nombre: str | None = None
    producto_sku: str | None = None
    cantidad: int
    precio_unitario: float
    iva_porcentaje: float
    subtotal: float

    model_config = {"from_attributes": True}


# ── Sale ────────────────────────────────────────────────────────────────────


class VentaCreate(BaseModel):
    """Create a sale with items and payments."""

    cliente_id: uuid.UUID
    # Optional in single-sucursal deployments: omitted → resolved to the
    # seeded "Sucursal Principal" server-side (see app.shared.sucursal).
    sucursal_id: uuid.UUID | None = None
    items: list[DetalleVentaCreate] = Field(..., min_length=1)
    pagos: list[PagoCreate] = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_pagos_total(self) -> "VentaCreate":
        """Ensure total payments cover at least the items total."""
        items_total = sum(
            self._calc_subtotal(i.precio_unitario, i.cantidad, i.iva_porcentaje)
            for i in self.items
        )
        pagos_total = sum(p.monto for p in self.pagos)
        if pagos_total < items_total:
            raise ValueError(
                f"Total payments ({pagos_total:.2f}) are less than "
                f"items total ({items_total:.2f})"
            )
        return self

    @staticmethod
    def _calc_subtotal(
        precio_unitario: float, cantidad: int, iva_porcentaje: float
    ) -> float:
        """Calculate line subtotal with IVA included."""
        from app.productos.service import calcular_iva

        iva = calcular_iva(precio_unitario, iva_porcentaje)
        return round(iva["total"] * cantidad, 2)


class VentaResponse(BaseModel):
    """Complete sale response with items and payments."""

    id: uuid.UUID
    cliente_id: uuid.UUID
    cliente_nombre: str | None = None
    cliente_doc: str | None = None
    sucursal_id: uuid.UUID
    sucursal_nombre: str | None = None
    user_id: uuid.UUID
    user_nombre: str | None = None
    total: float
    iva_total: float
    estado: str
    created_at: datetime
    items: list[DetalleVentaResponse] = []
    pagos: list[PagoResponse] = []

    model_config = {"from_attributes": True}
