"""SQLAlchemy models for Inventario (stock) and MovimientoInventario."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.base import Base


class Inventario(Base):
    """Stock record — one per product per branch."""

    __tablename__ = "inventario"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    producto_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("productos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sucursal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sucursales.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stock_minimo: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    producto: Mapped["Producto"] = relationship("Producto", lazy="joined")  # noqa: F821
    sucursal: Mapped["Sucursal"] = relationship("Sucursal", lazy="joined")  # noqa: F821

    __table_args__ = (
        UniqueConstraint(
            "producto_id", "sucursal_id", name="uq_inventario_producto_sucursal"
        ),
    )

    def __repr__(self) -> str:
        return f"<Inventario prod={self.producto_id} suc={self.sucursal_id} qty={self.cantidad}>"


class MovimientoInventario(Base):
    """Audit trail for every stock movement (entry, exit, adjustment)."""

    __tablename__ = "movimientos_inventario"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    producto_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("productos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sucursal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sucursales.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tipo: Mapped[str] = mapped_column(
        String(20), nullable=False, default="ajuste"
    )
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_resultante: Mapped[int | None] = mapped_column(Integer, nullable=True)
    referencia_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    referencia_tipo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    producto: Mapped["Producto"] = relationship("Producto", lazy="joined")  # noqa: F821
    sucursal: Mapped["Sucursal"] = relationship("Sucursal", lazy="joined")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Movimiento {self.tipo} prod={self.producto_id} qty={self.cantidad:+d}>"
