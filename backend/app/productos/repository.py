"""Repository for Categoria and Producto models."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.productos.models import Categoria, Producto
from app.shared.base import BaseRepository


class CategoriaRepository(BaseRepository[Categoria]):
    """Repository for Categoria CRUD."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Categoria)

    async def get_by_nombre(self, nombre: str) -> Categoria | None:
        """Fetch a category by its unique name."""
        stmt = select(Categoria).where(Categoria.nombre == nombre)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_activas(self) -> Sequence[Categoria]:
        """List all active categories."""
        stmt = select(Categoria).where(Categoria.activo.is_(True)).order_by(Categoria.nombre)
        result = await self.session.execute(stmt)
        return result.scalars().all()


class ProductoRepository(BaseRepository[Producto]):
    """Repository for Producto CRUD with category filter and search."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Producto)

    async def get_by_sku(self, sku: str) -> Producto | None:
        """Fetch a product by its unique SKU."""
        stmt = select(Producto).where(Producto.codigo_sku == sku)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(
        self,
        query: str | None = None,
        categoria_id: uuid.UUID | None = None,
        activo: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Producto], int]:
        """Search products with optional filters. Returns (items, total)."""
        from sqlalchemy.orm import joinedload

        base_stmt = select(Producto).options(joinedload(Producto.categoria, innerjoin=False))

        filters = []
        if query:
            like = f"%{query}%"
            filters.append(
                or_(
                    Producto.nombre.ilike(like),
                    Producto.codigo_sku.ilike(like),
                    Producto.descripcion.ilike(like),
                )
            )
        if categoria_id is not None:
            filters.append(Producto.categoria_id == categoria_id)
        if activo is not None:
            filters.append(Producto.activo == activo)

        if filters:
            base_stmt = base_stmt.where(*filters)

        # Count
        count_stmt = base_stmt.with_only_columns(Producto.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.scalars().all())

        # Paginated
        stmt = base_stmt.order_by(Producto.nombre).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.unique().scalars().all()

        return items, total
