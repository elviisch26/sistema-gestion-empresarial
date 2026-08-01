"""Service layer for Cliente management."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.clientes.models import Cliente
from app.clientes.repository import ClienteRepository
from app.shared.exceptions import Conflict, NotFound


class ClienteService:
    """Cliente CRUD with document uniqueness validation."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = ClienteRepository(db)

    async def create_cliente(
        self,
        nombre: str,
        tipo_doc: str,
        num_doc: str,
        sucursal_id: uuid.UUID,
        email: str | None = None,
        telefono: str | None = None,
        direccion: str | None = None,
    ) -> Cliente:
        """Create a new client. Validates document uniqueness."""
        existing = await self.repo.get_by_documento(tipo_doc, num_doc, sucursal_id)
        if existing:
            raise Conflict(
                detail=f"Client with {tipo_doc} {num_doc} already exists in this branch"
            )

        cliente = Cliente(
            nombre=nombre,
            email=email,
            telefono=telefono,
            direccion=direccion,
            tipo_doc=tipo_doc,
            num_doc=num_doc,
            sucursal_id=sucursal_id,
        )
        await self.repo.save(cliente)
        return cliente

    async def get_cliente(self, cliente_id: uuid.UUID) -> Cliente:
        """Get a single client."""
        cliente = await self.repo.get(cliente_id)
        if not cliente:
            raise NotFound(detail="Client not found")
        return cliente

    async def get_cliente_with_ventas(
        self, cliente_id: uuid.UUID
    ) -> tuple[Cliente, int]:
        """Get a client with total sales count."""
        cliente = await self.get_cliente(cliente_id)
        total_ventas = await self.repo.get_ventas_count(cliente_id)
        return cliente, total_ventas

    async def list_clientes(
        self,
        query: str | None = None,
        sucursal_id: uuid.UUID | None = None,
        activo: bool | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Cliente], int]:
        """List/search clients."""
        return await self.repo.search(
            query=query,
            sucursal_id=sucursal_id,
            activo=activo,
            skip=skip,
            limit=limit,
        )

    async def update_cliente(
        self,
        cliente_id: uuid.UUID,
        nombre: str | None = None,
        email: str | None = None,
        telefono: str | None = None,
        direccion: str | None = None,
        tipo_doc: str | None = None,
        num_doc: str | None = None,
    ) -> Cliente:
        """Update client fields."""
        cliente = await self.repo.get(cliente_id)
        if not cliente:
            raise NotFound(detail="Client not found")

        if nombre is not None:
            cliente.nombre = nombre
        if email is not None:
            cliente.email = email
        if telefono is not None:
            cliente.telefono = telefono
        if direccion is not None:
            cliente.direccion = direccion
        if tipo_doc is not None and num_doc is not None:
            # Check uniqueness if doc type/number changed
            existing = await self.repo.get_by_documento(
                tipo_doc, num_doc, cliente.sucursal_id
            )
            if existing and existing.id != cliente_id:
                raise Conflict(
                    detail=f"Client with {tipo_doc} {num_doc} already exists in this branch"
                )
            cliente.tipo_doc = tipo_doc
            cliente.num_doc = num_doc
        elif tipo_doc is not None:
            cliente.tipo_doc = tipo_doc
        elif num_doc is not None:
            cliente.num_doc = num_doc

        await self.repo.session.flush()
        await self.repo.session.refresh(cliente)
        return cliente

    async def deactivate_cliente(self, cliente_id: uuid.UUID) -> Cliente:
        """Deactivate a client."""
        cliente = await self.repo.get(cliente_id)
        if not cliente:
            raise NotFound(detail="Client not found")
        cliente.activo = False
        await self.repo.session.flush()
        await self.repo.session.refresh(cliente)
        return cliente
