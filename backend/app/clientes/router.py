"""Router for Cliente management endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.clientes.schemas import (
    ClienteCreate,
    ClienteDetailResponse,
    ClienteResponse,
    ClienteUpdate,
)
from app.clientes.service import ClienteService
from app.core.database import get_db
from app.core.dependencies import require_permission
from app.shared.schemas import MessageResponse, PaginatedResponse
from app.shared.sucursal import resolve_sucursal_id

router = APIRouter()


@router.get("", response_model=PaginatedResponse[ClienteResponse])
async def list_clientes(
    _: dict = Depends(require_permission("clientes.list")),
    db: AsyncSession = Depends(get_db),
    query: str | None = Query(None, description="Search by name/doc/email/phone"),
    sucursal_id: uuid.UUID | None = Query(None),
    activo: bool | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List/search clients with pagination."""
    service = ClienteService(db)
    items, total = await service.list_clientes(
        query=query,
        sucursal_id=sucursal_id,
        activo=activo,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    return PaginatedResponse[ClienteResponse](
        items=[ClienteResponse.model_validate(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


@router.post("", response_model=ClienteResponse, status_code=201)
async def create_cliente(
    body: ClienteCreate,
    _: dict = Depends(require_permission("clientes.create")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new client."""
    service = ClienteService(db)
    cliente = await service.create_cliente(
        nombre=body.nombre,
        tipo_doc=body.tipo_doc,
        num_doc=body.num_doc,
        sucursal_id=await resolve_sucursal_id(db, body.sucursal_id),
        email=body.email,
        telefono=body.telefono,
        direccion=body.direccion,
    )
    return ClienteResponse.model_validate(cliente)


@router.get("/{cliente_id}", response_model=ClienteDetailResponse)
async def get_cliente(
    cliente_id: uuid.UUID,
    _: dict = Depends(require_permission("clientes.read")),
    db: AsyncSession = Depends(get_db),
):
    """Get a single client with sales history count."""
    service = ClienteService(db)
    cliente, total_ventas = await service.get_cliente_with_ventas(cliente_id)
    return ClienteDetailResponse(
        **ClienteResponse.model_validate(cliente).model_dump(),
        total_ventas=total_ventas,
    )


@router.put("/{cliente_id}", response_model=ClienteResponse)
async def update_cliente(
    cliente_id: uuid.UUID,
    body: ClienteUpdate,
    _: dict = Depends(require_permission("clientes.update")),
    db: AsyncSession = Depends(get_db),
):
    """Update a client."""
    service = ClienteService(db)
    cliente = await service.update_cliente(
        cliente_id=cliente_id,
        nombre=body.nombre,
        email=body.email,
        telefono=body.telefono,
        direccion=body.direccion,
        tipo_doc=body.tipo_doc,
        num_doc=body.num_doc,
    )
    return ClienteResponse.model_validate(cliente)


@router.delete("/{cliente_id}", response_model=MessageResponse)
async def deactivate_cliente(
    cliente_id: uuid.UUID,
    _: dict = Depends(require_permission("clientes.delete")),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate a client (soft-delete)."""
    service = ClienteService(db)
    await service.deactivate_cliente(cliente_id)
    return MessageResponse(message="Client deactivated successfully")
