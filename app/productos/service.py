"""Service layer for Productos and Categorias management with IVA math."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.productos.models import Categoria, Producto
from app.productos.repository import CategoriaRepository, ProductoRepository
from app.shared.exceptions import Conflict, NotFound


def calcular_iva(precio: float, iva_porcentaje: float) -> dict[str, float]:
    """Calculate IVA breakdown for a given price and IVA percentage.

    Returns::

        {"base": base_value, "iva_amount": iva_value, "total": total_value, "iva_porcentaje": pct}
    """
    # Use Decimal for precision, round to 2 decimal places
    price_dec = Decimal(str(precio))
    iva_pct = Decimal(str(iva_porcentaje))
    iva_factor = iva_pct / Decimal("100")

    # total = price (which is the final price including IVA concept)
    # base = price / (1 + iva_factor)
    # iva_amount = total - base
    total = price_dec
    base = (price_dec / (Decimal("1") + iva_factor)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    iva_amount = (total - base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "base": float(base),
        "iva_amount": float(iva_amount),
        "total": float(total),
        "iva_porcentaje": float(iva_pct),
    }


class CategoriaService:
    """Categoria CRUD."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = CategoriaRepository(db)

    async def create(self, nombre: str, descripcion: str | None = None) -> Categoria:
        existing = await self.repo.get_by_nombre(nombre)
        if existing:
            raise Conflict(detail=f"Category '{nombre}' already exists")
        cat = Categoria(nombre=nombre, descripcion=descripcion)
        await self.repo.save(cat)
        return cat

    async def get(self, categoria_id: uuid.UUID) -> Categoria:
        cat = await self.repo.get(categoria_id)
        if not cat:
            raise NotFound(detail="Category not found")
        return cat

    async def list(self) -> Sequence[Categoria]:
        return await self.repo.list_activas()

    async def update(
        self, categoria_id: uuid.UUID, nombre: str | None, descripcion: str | None
    ) -> Categoria:
        cat = await self.repo.get(categoria_id)
        if not cat:
            raise NotFound(detail="Category not found")
        if nombre is not None:
            existing = await self.repo.get_by_nombre(nombre)
            if existing and existing.id != categoria_id:
                raise Conflict(detail=f"Category '{nombre}' already exists")
            cat.nombre = nombre
        if descripcion is not None:
            cat.descripcion = descripcion
        await self.repo.session.flush()
        return cat

    async def delete(self, categoria_id: uuid.UUID) -> None:
        cat = await self.repo.get(categoria_id)
        if not cat:
            raise NotFound(detail="Category not found")
        cat.activo = False
        await self.repo.session.flush()


class ProductoService:
    """Producto CRUD with IVA math and SKU validation."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = ProductoRepository(db)

    async def create_producto(
        self,
        codigo_sku: str,
        nombre: str,
        precio: float,
        iva_porcentaje: float = 21.00,
        descripcion: str | None = None,
        categoria_id: uuid.UUID | None = None,
    ) -> Producto:
        existing = await self.repo.get_by_sku(codigo_sku)
        if existing:
            raise Conflict(detail=f"Product with SKU '{codigo_sku}' already exists")

        producto = Producto(
            codigo_sku=codigo_sku,
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            iva_porcentaje=iva_porcentaje,
            categoria_id=categoria_id,
        )
        await self.repo.save(producto)
        return producto

    async def get_producto(self, producto_id: uuid.UUID) -> Producto:
        producto = await self.repo.get(producto_id)
        if not producto:
            raise NotFound(detail="Product not found")
        return producto

    async def list_productos(
        self,
        query: str | None = None,
        categoria_id: uuid.UUID | None = None,
        activo: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Producto], int]:
        return await self.repo.search(
            query=query,
            categoria_id=categoria_id,
            activo=activo,
            skip=skip,
            limit=limit,
        )

    async def update_producto(
        self,
        producto_id: uuid.UUID,
        codigo_sku: str | None = None,
        nombre: str | None = None,
        descripcion: str | None = None,
        precio: float | None = None,
        iva_porcentaje: float | None = None,
        categoria_id: uuid.UUID | None = None,
    ) -> Producto:
        producto = await self.repo.get(producto_id)
        if not producto:
            raise NotFound(detail="Product not found")

        if codigo_sku is not None and codigo_sku != producto.codigo_sku:
            existing = await self.repo.get_by_sku(codigo_sku)
            if existing:
                raise Conflict(detail=f"SKU '{codigo_sku}' already exists")
            producto.codigo_sku = codigo_sku
        if nombre is not None:
            producto.nombre = nombre
        if descripcion is not None:
            producto.descripcion = descripcion
        if precio is not None:
            producto.precio = precio
        if iva_porcentaje is not None:
            producto.iva_porcentaje = iva_porcentaje
        if categoria_id is not None:
            producto.categoria_id = categoria_id

        await self.repo.session.flush()
        return producto

    async def deactivate_producto(self, producto_id: uuid.UUID) -> Producto:
        producto = await self.repo.get(producto_id)
        if not producto:
            raise NotFound(detail="Product not found")
        producto.activo = False
        await self.repo.session.flush()
        return producto

    @staticmethod
    def get_iva_breakdown(precio: float, iva_porcentaje: float) -> dict[str, Any]:
        """Calculate IVA breakdown for a product."""
        return calcular_iva(precio, iva_porcentaje)
