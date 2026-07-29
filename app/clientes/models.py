"""SQLAlchemy model for Cliente (Client)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.base import Base


class Cliente(Base):
    """Client / customer entity — branch-scoped with document type+number uniqueness."""

    __tablename__ = "clientes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    telefono: Mapped[str | None] = mapped_column(String(50), nullable=True)
    direccion: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tipo_doc: Mapped[str] = mapped_column(
        String(20), nullable=False, default="DNI"
    )
    num_doc: Mapped[str] = mapped_column(String(50), nullable=False)
    sucursal_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sucursales.id"), nullable=False, index=True
    )
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "tipo_doc", "num_doc", name="uq_cliente_tipo_doc_num_doc"
        ),
    )

    def __repr__(self) -> str:
        return f"<Cliente {self.tipo_doc} {self.num_doc} — {self.nombre}>"
