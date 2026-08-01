"""Repository for Cliente model — extends BaseRepository with doc lookup."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clientes.models import Cliente
from app.shared.base import BaseRepository


class ClienteRepository(BaseRepository[Cliente]):
    """Repository for Cliente CRUD with document lookup and search."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Cliente)

    async def get_by_documento(
        self, tipo_doc: str, num_doc: str, sucursal_id: uuid.UUID | None = None
    ) -> Cliente | None:
        """Find a client by document type+number, optionally scoped to branch."""
        stmt = select(Cliente).where(
            Cliente.tipo_doc == tipo_doc, Cliente.num_doc == num_doc
        )
        if sucursal_id is not None:
            stmt = stmt.where(Cliente.sucursal_id == sucursal_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search(
        self,
        query: str | None = None,
        sucursal_id: uuid.UUID | None = None,
        activo: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Cliente], int]:
        """Search clients with optional filters. Returns (items, total)."""
        base_stmt = select(Cliente)

        filters = []
        if query:
            like = f"%{query}%"
            filters.append(
                or_(
                    Cliente.nombre.ilike(like),
                    Cliente.num_doc.ilike(like),
                    Cliente.email.ilike(like),
                    Cliente.telefono.ilike(like),
                )
            )
        if sucursal_id is not None:
            filters.append(Cliente.sucursal_id == sucursal_id)
        if activo is not None:
            filters.append(Cliente.activo == activo)

        if filters:
            base_stmt = base_stmt.where(*filters)

        # Count
        count_stmt = base_stmt.with_only_columns(Cliente.id)
        count_result = await self.session.execute(count_stmt)
        total = len(count_result.scalars().all())

        # Paginated
        stmt = base_stmt.order_by(Cliente.nombre).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def get_ventas_count(self, cliente_id: uuid.UUID) -> int:
        """Get the total number of sales for a client.

        Uses raw SQL count to avoid circular import (ventas module not yet loaded).
        """
        from sqlalchemy import text

        stmt = text(
            "SELECT COUNT(*) FROM ventas WHERE cliente_id = :cid"
        )
        result = await self.session.execute(stmt, {"cid": str(cliente_id)})
        return result.scalar() or 0
