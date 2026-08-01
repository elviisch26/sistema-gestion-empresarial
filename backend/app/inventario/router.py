"""Router for Inventory Control endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import require_permission
from app.inventario.schemas import AjusteRequest, MovimientoResponse, StockResponse
from app.inventario.service import StockService
from app.productos.service import ProductoService
from app.shared.exceptions import BadRequest
from app.shared.schemas import PaginatedResponse
from app.shared.sucursal import resolve_sucursal_id

router = APIRouter()


@router.get("", response_model=PaginatedResponse[StockResponse])
async def list_stock(
    _: dict = Depends(require_permission("inventario.list")),
    db: AsyncSession = Depends(get_db),
    sucursal_id: uuid.UUID | None = Query(None),
    producto_id: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List stock records filtered by branch and/or product."""
    service = StockService(db)
    items, total = await service.list_stock(
        sucursal_id=sucursal_id,
        producto_id=producto_id,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[StockResponse](
        items=[_stock_to_response(s) for s in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.get("/bajo-stock", response_model=PaginatedResponse[StockResponse])
async def list_bajo_stock(
    _: dict = Depends(require_permission("inventario.list")),
    db: AsyncSession = Depends(get_db),
    sucursal_id: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List products with stock at or below minimum."""
    service = StockService(db)
    items, total = await service.list_bajo_stock(
        sucursal_id=sucursal_id,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[StockResponse](
        items=[_stock_to_response(s) for s in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.post("/ajustar", response_model=StockResponse, status_code=201)
async def ajustar_stock(
    body: AjusteRequest,
    _: dict = Depends(require_permission("inventario.ajustar")),
    db: AsyncSession = Depends(get_db),
):
    """Manually adjust stock for a product in a branch."""
    # Validate product exists
    prod_service = ProductoService(db)
    await prod_service.get_producto(body.producto_id)

    service = StockService(db)
    stock = await service.adjust(
        producto_id=body.producto_id,
        sucursal_id=await resolve_sucursal_id(db, body.sucursal_id),
        cantidad=body.cantidad,
        tipo="ajuste",
        referencia_id=None,
        referencia_tipo="manual",
    )
    return _stock_to_response(stock)


@router.get("/movimientos", response_model=PaginatedResponse[MovimientoResponse])
async def list_movimientos(
    _: dict = Depends(require_permission("inventario.movimientos")),
    db: AsyncSession = Depends(get_db),
    producto_id: uuid.UUID | None = Query(None),
    sucursal_id: uuid.UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List stock movement history."""
    service = StockService(db)
    items, total = await service.get_movements(
        producto_id=producto_id,
        sucursal_id=sucursal_id,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[MovimientoResponse](
        items=[_mov_to_response(m) for m in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


# ── Helpers ─────────────────────────────────────────────────────────────────


def _stock_to_response(s) -> StockResponse:
    """Convert Inventario ORM to StockResponse."""
    return StockResponse(
        id=s.id,
        producto_id=s.producto_id,
        producto_nombre=s.producto.nombre if s.producto else None,
        producto_sku=s.producto.codigo_sku if s.producto else None,
        sucursal_id=s.sucursal_id,
        sucursal_nombre=s.sucursal.nombre if s.sucursal else None,
        cantidad=s.cantidad,
        stock_minimo=s.stock_minimo,
        created_at=s.created_at,
        updated_at=s.updated_at,
    )


def _mov_to_response(m) -> MovimientoResponse:
    """Convert MovimientoInventario ORM to MovimientoResponse."""
    return MovimientoResponse(
        id=m.id,
        producto_id=m.producto_id,
        producto_nombre=m.producto.nombre if m.producto else None,
        producto_sku=m.producto.codigo_sku if m.producto else None,
        sucursal_id=m.sucursal_id,
        sucursal_nombre=m.sucursal.nombre if m.sucursal else None,
        tipo=m.tipo,
        cantidad=m.cantidad,
        stock_resultante=m.stock_resultante,
        referencia_id=m.referencia_id,
        referencia_tipo=m.referencia_tipo,
        created_at=m.created_at,
    )
