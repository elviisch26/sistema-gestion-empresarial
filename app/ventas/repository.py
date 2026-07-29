"""Repository for Venta, DetalleVenta, and VentaPago models."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.shared.base import BaseRepository
from app.ventas.models import DetalleVenta, Venta, VentaPago


class VentaRepository(BaseRepository[Venta]):
    """Repository for Venta CRUD with filtering and eager loading."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Venta)

    async def get_with_all(self, venta_id: uuid.UUID) -> Venta | None:
        """Fetch a sale with all relationships eagerly loaded."""
        stmt = (
            select(Venta)
            .options(
                joinedload(Venta.cliente),
                joinedload(Venta.sucursal),
                joinedload(Venta.user),
                joinedload(Venta.detalles).joinedload(DetalleVenta.producto),
                joinedload(Venta.pagos),
            )
            .where(Venta.id == venta_id)
        )
        result = await self.session.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def search(
        self,
        cliente_id: uuid.UUID | None = None,
        sucursal_id: uuid.UUID | None = None,
        estado: str | None = None,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Venta], int]:
        """Search sales with optional filters."""
        stmt = (
            select(Venta)
            .options(
                joinedload(Venta.cliente),
                joinedload(Venta.sucursal),
                joinedload(Venta.user),
            )
        )

        filters = []
        if cliente_id is not None:
            filters.append(Venta.cliente_id == cliente_id)
        if sucursal_id is not None:
            filters.append(Venta.sucursal_id == sucursal_id)
        if estado is not None:
            filters.append(Venta.estado == estado)
        if fecha_desde is not None:
            filters.append(Venta.created_at >= datetime.combine(fecha_desde, datetime.min.time()))
        if fecha_hasta is not None:
            filters.append(Venta.created_at <= datetime.combine(fecha_hasta, datetime.max.time()))

        if filters:
            stmt = stmt.where(*filters)

        # Count
        count_stmt = stmt.with_only_columns(Venta.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.unique().scalars().all())

        # Paginated
        stmt = stmt.order_by(Venta.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.unique().scalars().all()

        return items, total


class DetalleVentaRepository(BaseRepository[DetalleVenta]):
    """Repository for DetalleVenta queries."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, DetalleVenta)

    async def list_by_venta(self, venta_id: uuid.UUID) -> Sequence[DetalleVenta]:
        """List all items for a sale."""
        stmt = (
            select(DetalleVenta)
            .options(joinedload(DetalleVenta.producto))
            .where(DetalleVenta.venta_id == venta_id)
        )
        result = await self.session.execute(stmt)
        return result.unique().scalars().all()


class VentaPagoRepository(BaseRepository[VentaPago]):
    """Repository for VentaPago queries."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, VentaPago)

    async def list_by_venta(self, venta_id: uuid.UUID) -> Sequence[VentaPago]:
        """List all payments for a sale."""
        stmt = (
            select(VentaPago)
            .where(VentaPago.venta_id == venta_id)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
