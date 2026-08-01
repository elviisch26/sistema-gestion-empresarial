"""Router for Sales Management endpoints."""

from __future__ import annotations

import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_permission
from app.shared.schemas import MessageResponse, PaginatedResponse
from app.shared.sucursal import resolve_sucursal_id
from app.ventas.schemas import (
    DetalleVentaResponse,
    PagoResponse,
    VentaCreate,
    VentaResponse,
)
from app.ventas.service import VentaService

router = APIRouter()


@router.get("", response_model=PaginatedResponse[VentaResponse])
async def list_ventas(
    _: dict = Depends(require_permission("ventas.list")),
    db: AsyncSession = Depends(get_db),
    cliente_id: uuid.UUID | None = Query(None),
    sucursal_id: uuid.UUID | None = Query(None),
    estado: str | None = Query(None),
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List sales with optional filters (paginated)."""
    service = VentaService(db)
    items, total = await service.list(
        cliente_id=cliente_id,
        sucursal_id=sucursal_id,
        estado=estado,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[VentaResponse](
        items=[_venta_to_response(v) for v in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.post("", response_model=VentaResponse, status_code=201)
async def create_venta(
    body: VentaCreate,
    current_user: dict = Depends(get_current_user),
    _: dict = Depends(require_permission("ventas.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new sale atomically (validates stock → deducts → persists)."""
    service = VentaService(db)
    venta = await service.create(
        cliente_id=body.cliente_id,
        sucursal_id=await resolve_sucursal_id(db, body.sucursal_id),
        user_id=uuid.UUID(current_user["id"]),
        items=[item.model_dump() for item in body.items],
        pagos=[pago.model_dump() for pago in body.pagos],
    )
    return _venta_to_response(venta)


@router.get("/{venta_id}", response_model=VentaResponse)
async def get_venta(
    venta_id: uuid.UUID,
    _: dict = Depends(require_permission("ventas.read")),
    db: AsyncSession = Depends(get_db),
):
    """Get a sale by ID with all details and payments."""
    service = VentaService(db)
    venta = await service.get(venta_id)
    return _venta_to_response(venta)


@router.post("/{venta_id}/anular", response_model=VentaResponse)
async def anular_venta(
    venta_id: uuid.UUID,
    _: dict = Depends(require_permission("ventas.anular")),
    db: AsyncSession = Depends(get_db),
):
    """Void a sale and restore stock for all items."""
    service = VentaService(db)
    venta = await service.anular(venta_id)
    return _venta_to_response(venta)


@router.get("/{venta_id}/recibo", responses={200: {"content": {"application/pdf": {}}}})
async def get_recibo_pdf(
    venta_id: uuid.UUID,
    _: dict = Depends(require_permission("ventas.read")),
    db: AsyncSession = Depends(get_db),
):
    """Generate a PDF receipt for a sale."""
    from app.ventas.receipt import generar_recibo

    service = VentaService(db)
    venta = await service.get(venta_id)

    pdf_bytes = await generar_recibo(venta)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="recibo-{venta_id}.pdf"'
        },
    )


# ── Helpers ─────────────────────────────────────────────────────────────────


def _venta_to_response(v) -> VentaResponse:
    """Convert Venta ORM to VentaResponse with nested items and payments."""
    return VentaResponse(
        id=v.id,
        cliente_id=v.cliente_id,
        cliente_nombre=v.cliente.nombre if v.cliente else None,
        cliente_doc=(
            f"{v.cliente.tipo_doc} {v.cliente.num_doc}" if v.cliente else None
        ),
        sucursal_id=v.sucursal_id,
        sucursal_nombre=v.sucursal.nombre if v.sucursal else None,
        user_id=v.user_id,
        user_nombre=(
            f"{v.user.nombre} {v.user.apellido}" if v.user else None
        ),
        total=float(v.total),
        iva_total=float(v.iva_total),
        estado=v.estado,
        created_at=v.created_at,
        items=[
            DetalleVentaResponse(
                id=d.id,
                venta_id=d.venta_id,
                producto_id=d.producto_id,
                producto_nombre=d.producto.nombre if d.producto else None,
                producto_sku=d.producto.codigo_sku if d.producto else None,
                cantidad=d.cantidad,
                precio_unitario=float(d.precio_unitario),
                iva_porcentaje=float(d.iva_porcentaje),
                subtotal=float(d.subtotal),
            )
            for d in v.detalles
        ],
        pagos=[
            PagoResponse(
                id=p.id,
                venta_id=p.venta_id,
                monto=float(p.monto),
                metodo_pago=p.metodo_pago,
                created_at=p.created_at,
            )
            for p in v.pagos
        ],
    )
