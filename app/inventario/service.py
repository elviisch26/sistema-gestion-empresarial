"""Service layer for inventory management (stock adjustments, validation, queries)."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.inventario.models import Inventario, MovimientoInventario
from app.inventario.repository import InventarioRepository, MovimientoRepository
from app.productos.models import Producto
from app.shared.exceptions import BadRequest, NotFound


class StockService:
    """Inventory stock operations: query, validate, adjust, and audit."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = InventarioRepository(db)
        self.mov_repo = MovimientoRepository(db)
        self.db = db

    async def get_stock(
        self, producto_id: uuid.UUID, sucursal_id: uuid.UUID
    ) -> Inventario:
        """Get stock record for a product in a branch."""
        stock = await self.repo.get_by_producto_sucursal(producto_id, sucursal_id)
        if not stock:
            raise NotFound(detail="Stock record not found for this product/branch")
        return stock

    async def list_stock(
        self,
        sucursal_id: uuid.UUID | None = None,
        producto_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Inventario], int]:
        """List stock with optional filters."""
        return await self.repo.list_by_sucursal(
            sucursal_id=sucursal_id,
            producto_id=producto_id,
            skip=skip,
            limit=limit,
        )

    async def list_bajo_stock(
        self,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Inventario], int]:
        """List products at or below minimum stock."""
        return await self.repo.list_bajo_stock(
            sucursal_id=sucursal_id, skip=skip, limit=limit
        )

    async def validate_stock(
        self, producto_id: uuid.UUID, sucursal_id: uuid.UUID, cantidad: int
    ) -> bool:
        """Check if there is enough stock for the requested quantity.

        Returns True if stock >= cantidad, False otherwise.
        """
        stock = await self.repo.get_by_producto_sucursal(producto_id, sucursal_id)
        if stock is None:
            return False
        return stock.cantidad >= cantidad

    async def adjust(
        self,
        producto_id: uuid.UUID,
        sucursal_id: uuid.UUID,
        cantidad: int,
        tipo: str = "ajuste",
        referencia_id: str | None = None,
        referencia_tipo: str | None = None,
        motivo: str | None = None,
    ) -> Inventario:
        """Adjust stock for a product in a branch.

        Creates or updates the Inventario record and logs a MovimientoInventario.
        ``cantidad`` can be positive (add) or negative (remove).

        For tipo='salida', validates sufficient stock before deducting.
        """
        stock = await self.repo.get_by_producto_sucursal(producto_id, sucursal_id)

        if stock is None:
            # First-time entry — create stock record
            if cantidad < 0:
                raise BadRequest(
                    detail="Cannot deduct from non-existent stock record"
                )
            stock = Inventario(
                producto_id=producto_id,
                sucursal_id=sucursal_id,
                cantidad=0,
                stock_minimo=0,
            )
            self.db.add(stock)
            await self.db.flush()

        if cantidad < 0 and stock.cantidad + cantidad < 0:
            raise BadRequest(
                detail=f"Insufficient stock: have {stock.cantidad}, need {abs(cantidad)}"
            )

        old_cantidad = stock.cantidad
        stock.cantidad += cantidad
        await self.db.flush()

        # Log movement
        mov = MovimientoInventario(
            producto_id=producto_id,
            sucursal_id=sucursal_id,
            tipo=tipo,
            cantidad=cantidad,
            stock_resultante=stock.cantidad,
            referencia_id=referencia_id,
            referencia_tipo=referencia_tipo,
        )
        self.db.add(mov)
        await self.db.flush()
        await self.db.refresh(stock)

        return stock

    async def get_or_create_stock(
        self, producto_id: uuid.UUID, sucursal_id: uuid.UUID
    ) -> Inventario:
        """Get existing stock record or create one with zero quantity."""
        stock = await self.repo.get_by_producto_sucursal(producto_id, sucursal_id)
        if stock:
            return stock

        stock = Inventario(
            producto_id=producto_id,
            sucursal_id=sucursal_id,
            cantidad=0,
            stock_minimo=0,
        )
        self.db.add(stock)
        await self.db.flush()
        await self.db.refresh(stock)
        return stock

    async def get_movements(
        self,
        producto_id: uuid.UUID | None = None,
        sucursal_id: uuid.UUID | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[MovimientoInventario], int]:
        """List movement history with optional filters."""
        return await self.mov_repo.list_by_producto_sucursal(
            producto_id=producto_id,
            sucursal_id=sucursal_id,
            skip=skip,
            limit=limit,
        )
