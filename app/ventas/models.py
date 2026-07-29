"""SQLAlchemy models for Venta (Sales), DetalleVenta, and VentaPago."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.base import Base


class Venta(Base):
    """Sale transaction — header record."""

    __tablename__ = "ventas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    cliente_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clientes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    sucursal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sucursales.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    total: Mapped[float] = mapped_column(
        Numeric(14, 2), nullable=False, default=0
    )
    iva_total: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False, default=0
    )
    estado: Mapped[str] = mapped_column(
        String(20), nullable=False, default="completada", server_default=text("'completada'")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    cliente: Mapped["Cliente"] = relationship("Cliente", lazy="joined")  # noqa: F821
    sucursal: Mapped["Sucursal"] = relationship("Sucursal", lazy="joined")  # noqa: F821
    user: Mapped["User"] = relationship("User", lazy="joined")  # noqa: F821
    detalles: Mapped[list["DetalleVenta"]] = relationship(
        "DetalleVenta", back_populates="venta", lazy="selectin",
        cascade="all, delete-orphan",
    )
    pagos: Mapped[list["VentaPago"]] = relationship(
        "VentaPago", back_populates="venta", lazy="selectin",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Venta {self.id} total={self.total} estado={self.estado}>"


class DetalleVenta(Base):
    """Individual line item within a sale."""

    __tablename__ = "detalles_venta"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    venta_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ventas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    producto_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("productos.id", ondelete="RESTRICT"),
        nullable=False,
    )
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    iva_porcentaje: Mapped[float] = mapped_column(
        Numeric(4, 2), nullable=False
    )
    subtotal: Mapped[float] = mapped_column(
        Numeric(14, 2), nullable=False
    )

    # Relationships
    venta: Mapped["Venta"] = relationship("Venta", back_populates="detalles")
    producto: Mapped["Producto"] = relationship("Producto", lazy="joined")  # noqa: F821

    def __repr__(self) -> str:
        return f"<DetalleVenta prod={self.producto_id} qty={self.cantidad} sub={self.subtotal}>"


class VentaPago(Base):
    """Payment record for a sale (multiple payments per sale allowed)."""

    __tablename__ = "ventas_pagos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    venta_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ventas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    monto: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    metodo_pago: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    venta: Mapped["Venta"] = relationship("Venta", back_populates="pagos")

    def __repr__(self) -> str:
        return f"<VentaPago {self.metodo_pago} {self.monto}>"
