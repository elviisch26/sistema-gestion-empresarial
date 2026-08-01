"""Router for Productos and Categorias management endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import require_permission
from app.productos.schemas import (
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
    IVABreakdown,
    ProductoCreate,
    ProductoResponse,
    ProductoUpdate,
)
from app.productos.service import CategoriaService, ProductoService
from app.shared.schemas import MessageResponse, PaginatedResponse

router = APIRouter()


# ── Categorias ──────────────────────────────────────────────────────


@router.get("/categorias", response_model=list[CategoriaResponse])
async def list_categorias(
    _: dict = Depends(require_permission("productos.list")),
    db: AsyncSession = Depends(get_db),
):
    """List all active categories."""
    service = CategoriaService(db)
    cats = await service.list()
    return [CategoriaResponse.model_validate(c) for c in cats]


@router.post("/categorias", response_model=CategoriaResponse, status_code=201)
async def create_categoria(
    body: CategoriaCreate,
    _: dict = Depends(require_permission("productos.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new category."""
    service = CategoriaService(db)
    cat = await service.create(nombre=body.nombre, descripcion=body.descripcion)
    return CategoriaResponse.model_validate(cat)


@router.put("/categorias/{categoria_id}", response_model=CategoriaResponse)
async def update_categoria(
    categoria_id: uuid.UUID,
    body: CategoriaUpdate,
    _: dict = Depends(require_permission("productos.update")),
    db: AsyncSession = Depends(get_db),
):
    """Update a category."""
    service = CategoriaService(db)
    cat = await service.update(
        categoria_id=categoria_id, nombre=body.nombre, descripcion=body.descripcion
    )
    return CategoriaResponse.model_validate(cat)


@router.delete("/categorias/{categoria_id}", response_model=MessageResponse)
async def delete_categoria(
    categoria_id: uuid.UUID,
    _: dict = Depends(require_permission("productos.delete")),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a category."""
    service = CategoriaService(db)
    await service.delete(categoria_id)
    return MessageResponse(message="Category deactivated successfully")


# ── Productos ───────────────────────────────────────────────────────


@router.get("", response_model=PaginatedResponse[ProductoResponse])
async def list_productos(
    _: dict = Depends(require_permission("productos.list")),
    db: AsyncSession = Depends(get_db),
    query: str | None = Query(None, description="Search by name/SKU/description"),
    categoria_id: uuid.UUID | None = Query(None),
    activo: bool | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List/search products with pagination and IVA breakdown."""
    service = ProductoService(db)
    items, total = await service.list_productos(
        query=query,
        categoria_id=categoria_id,
        activo=activo,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[ProductoResponse](
        items=[_producto_to_response(p) for p in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.post("", response_model=ProductoResponse, status_code=201)
async def create_producto(
    body: ProductoCreate,
    _: dict = Depends(require_permission("productos.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new product."""
    service = ProductoService(db)
    prod = await service.create_producto(
        codigo_sku=body.codigo_sku,
        nombre=body.nombre,
        precio=body.precio,
        iva_porcentaje=body.iva_porcentaje,
        descripcion=body.descripcion,
        categoria_id=body.categoria_id,
    )
    return _producto_to_response(prod)


@router.get("/{producto_id}", response_model=ProductoResponse)
async def get_producto(
    producto_id: uuid.UUID,
    _: dict = Depends(require_permission("productos.read")),
    db: AsyncSession = Depends(get_db),
):
    """Get a single product with IVA breakdown."""
    service = ProductoService(db)
    prod = await service.get_producto(producto_id)
    return _producto_to_response(prod)


@router.put("/{producto_id}", response_model=ProductoResponse)
async def update_producto(
    producto_id: uuid.UUID,
    body: ProductoUpdate,
    _: dict = Depends(require_permission("productos.update")),
    db: AsyncSession = Depends(get_db),
):
    """Update a product."""
    service = ProductoService(db)
    prod = await service.update_producto(
        producto_id=producto_id,
        codigo_sku=body.codigo_sku,
        nombre=body.nombre,
        descripcion=body.descripcion,
        precio=body.precio,
        iva_porcentaje=body.iva_porcentaje,
        categoria_id=body.categoria_id,
    )
    return _producto_to_response(prod)


@router.delete("/{producto_id}", response_model=MessageResponse)
async def deactivate_producto(
    producto_id: uuid.UUID,
    _: dict = Depends(require_permission("productos.delete")),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a product."""
    service = ProductoService(db)
    await service.deactivate_producto(producto_id)
    return MessageResponse(message="Product deactivated successfully")


# ── Helpers ─────────────────────────────────────────────────────────


def _producto_to_response(prod) -> ProductoResponse:
    """Convert Product ORM to ProductoResponse with IVA breakdown."""
    iva = ProductoService.get_iva_breakdown(
        float(prod.precio), float(prod.iva_porcentaje)
    )
    cat_nombre = prod.categoria.nombre if prod.categoria else None
    return ProductoResponse(
        id=prod.id,
        codigo_sku=prod.codigo_sku,
        nombre=prod.nombre,
        descripcion=prod.descripcion,
        precio=float(prod.precio),
        iva_porcentaje=float(prod.iva_porcentaje),
        categoria_id=prod.categoria_id,
        categoria_nombre=cat_nombre,
        activo=prod.activo,
        created_at=prod.created_at,
        iva_breakdown=IVABreakdown(**iva),
    )
