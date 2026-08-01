"""Repository for Inventario and MovimientoInventario models."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.inventario.models import Inventario, MovimientoInventario
from app.shared.base import BaseRepository


class InventarioRepository(BaseRepository[Inventario]):
    """Repository for stock CRUD and queries."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Inventario)

    async def get_by_producto_sucursal(
        self, producto_id: uuid.UUID, sucursal_id: uuid.UUID
    ) -> Inventario | None:
        """Fetch stock record for a specific product in a specific branch."""
        stmt = (
            select(Inventario)
            .options(joinedload(Inventario.producto), joinedload(Inventario.sucursal))
            .where(
                Inventario.producto_id == producto_id,
                Inventario.sucursal_id == sucursal_id,
            )
        )
        result = await self.session.execute(stmt)
        return result.unique().scalar_one_or_none()

    async def list_by_sucursal(
        self,
        sucursal_id: uuid.UUID | None = None,
        producto_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Inventario], int]:
        """List stock records with optional filters."""
        stmt = (
            select(Inventario)
            .options(joinedload(Inventario.producto), joinedload(Inventario.sucursal))
        )

        filters = []
        if sucursal_id is not None:
            filters.append(Inventario.sucursal_id == sucursal_id)
        if producto_id is not None:
            filters.append(Inventario.producto_id == producto_id)
        if filters:
            stmt = stmt.where(*filters)

        # Count
        count_stmt = stmt.with_only_columns(Inventario.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.unique().scalars().all())

        # Paginated
        stmt = stmt.order_by(Inventario.producto_id).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.unique().scalars().all()

        return items, total

    async def list_bajo_stock(
        self,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Inventario], int]:
        """List products where stock is at or below minimum."""
        stmt = (
            select(Inventario)
            .options(joinedload(Inventario.producto), joinedload(Inventario.sucursal))
            .where(Inventario.cantidad <= Inventario.stock_minimo)
        )
        if sucursal_id is not None:
            stmt = stmt.where(Inventario.sucursal_id == sucursal_id)

        count_stmt = stmt.with_only_columns(Inventario.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.unique().scalars().all())

        stmt = stmt.order_by(Inventario.cantidad.asc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.unique().scalars().all()

        return items, total


class MovimientoRepository(BaseRepository[MovimientoInventario]):
    """Repository for stock movement history."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, MovimientoInventario)

    async def list_by_producto_sucursal(
        self,
        producto_id: uuid.UUID | None = None,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[MovimientoInventario], int]:
        """List movements with optional filters."""
        stmt = (
            select(MovimientoInventario)
            .options(
                joinedload(MovimientoInventario.producto),
                joinedload(MovimientoInventario.sucursal),
            )
        )

        filters = []
        if producto_id is not None:
            filters.append(MovimientoInventario.producto_id == producto_id)
        if sucursal_id is not None:
            filters.append(MovimientoInventario.sucursal_id == sucursal_id)
        if filters:
            stmt = stmt.where(*filters)

        count_stmt = stmt.with_only_columns(MovimientoInventario.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.unique().scalars().all())

        stmt = stmt.order_by(MovimientoInventario.created_at.desc()).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.unique().scalars().all()

        return items, total
