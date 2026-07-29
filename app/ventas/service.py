"""Service layer for Sales Management with atomic UnitOfWork transactions."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.clientes.models import Cliente
from app.inventario.service import StockService
from app.productos.service import ProductoService
from app.shared.base import UnitOfWork
from app.shared.exceptions import BadRequest, NotFound
from app.ventas.models import DetalleVenta, Venta, VentaPago
from app.ventas.repository import DetalleVentaRepository, VentaPagoRepository, VentaRepository


def _calcular_subtotal(
    precio_unitario: float, cantidad: int, iva_porcentaje: float
) -> tuple[float, float]:
    """Calculate line subtotal (with IVA) and IVA amount for one line.

    Returns (subtotal_con_iva, iva_amount).
    """
    from app.productos.service import calcular_iva

    iva = calcular_iva(precio_unitario, iva_porcentaje)
    subtotal = round(iva["total"] * cantidad, 2)
    iva_amount = round(iva["iva_amount"] * cantidad, 2)
    return subtotal, iva_amount


class VentaService:
    """Sales operations: create (atomic), void (restore stock), query."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = VentaRepository(db)
        self.detalle_repo = DetalleVentaRepository(db)
        self.pago_repo = VentaPagoRepository(db)

    async def create(
        self,
        cliente_id: uuid.UUID,
        sucursal_id: uuid.UUID,
        user_id: uuid.UUID,
        items: list[dict],
        pagos: list[dict],
    ) -> Venta:
        """Create a sale atomically using UnitOfWork.

        1. Validate cliente exists
        2. Validate ALL products have enough stock
        3. Deduct stock for ALL items
        4. Create Venta + DetalleVenta + VentaPago rows
        5. Commit ALL or rollback ALL
        """
        async with UnitOfWork(self.db):
            # 1. Validate cliente
            from sqlalchemy import select

            stmt = select(Cliente).where(Cliente.id == cliente_id)
            result = await self.db.execute(stmt)
            cliente = result.scalar_one_or_none()
            if not cliente:
                raise NotFound(detail=f"Client {cliente_id} not found")

            # 2. Validate products exist and have stock
            stock_service = StockService(self.db)
            prod_service = ProductoService(self.db)

            for item in items:
                prod = await prod_service.get_producto(item["producto_id"])
                if not prod.activo:
                    raise BadRequest(
                        detail=f"Product '{prod.nombre}' is inactive"
                    )

                has_stock = await stock_service.validate_stock(
                    item["producto_id"], sucursal_id, item["cantidad"]
                )
                if not has_stock:
                    inv = await stock_service.get_or_create_stock(
                        item["producto_id"], sucursal_id
                    )
                    raise BadRequest(
                        detail=(
                            f"Insufficient stock for '{prod.nombre}': "
                            f"have {inv.cantidad}, need {item['cantidad']}"
                        )
                    )

            # 3. Deduct stock for ALL items
            for item in items:
                await stock_service.adjust(
                    producto_id=item["producto_id"],
                    sucursal_id=sucursal_id,
                    cantidad=-item["cantidad"],
                    tipo="salida",
                    referencia_tipo="venta",
                )

            # 4. Calculate totals and create Venta
            total_iva_amount = Decimal("0")
            total_general = Decimal("0")
            detalles_rows: list[DetalleVenta] = []

            for item in items:
                subtotal, iva_amount = _calcular_subtotal(
                    item["precio_unitario"], item["cantidad"], item["iva_porcentaje"]
                )
                total_iva_amount += Decimal(str(iva_amount))
                total_general += Decimal(str(subtotal))

                detalle = DetalleVenta(
                    producto_id=item["producto_id"],
                    cantidad=item["cantidad"],
                    precio_unitario=item["precio_unitario"],
                    iva_porcentaje=item["iva_porcentaje"],
                    subtotal=subtotal,
                )
                detalles_rows.append(detalle)

            venta = Venta(
                cliente_id=cliente_id,
                sucursal_id=sucursal_id,
                user_id=user_id,
                total=float(total_general.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                iva_total=float(total_iva_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                estado="completada",
            )
            self.db.add(venta)
            await self.db.flush()

            # Link detalles and pagos to venta
            for det in detalles_rows:
                det.venta_id = venta.id
                self.db.add(det)
            for pago_data in pagos:
                pago = VentaPago(
                    venta_id=venta.id,
                    monto=pago_data["monto"],
                    metodo_pago=pago_data["metodo_pago"],
                )
                self.db.add(pago)

            await self.db.flush()
            await self.db.refresh(venta)

        # After commit, fetch with relationships
        result = await self.repo.get_with_all(venta.id)
        if result is None:
            raise RuntimeError("Failed to load created sale")
        return result

    async def anular(self, venta_id: uuid.UUID) -> Venta:
        """Void a sale and restore stock for all items.

        1. Load sale with items
        2. Change estado = 'anulada'
        3. Restore stock for each item
        """
        async with UnitOfWork(self.db):
            venta = await self.repo.get_with_all(venta_id)
            if not venta:
                raise NotFound(detail=f"Sale {venta_id} not found")
            if venta.estado == "anulada":
                raise BadRequest(detail="Sale is already voided")

            venta.estado = "anulada"

            # Restore stock for all items
            stock_service = StockService(self.db)
            for detalle in venta.detalles:
                await stock_service.adjust(
                    producto_id=detalle.producto_id,
                    sucursal_id=venta.sucursal_id,
                    cantidad=detalle.cantidad,
                    tipo="entrada",
                    referencia_id=str(venta.id),
                    referencia_tipo="anulacion_venta",
                )

            await self.db.flush()
            await self.db.refresh(venta)

        # Reload
        result = await self.repo.get_with_all(venta.id)
        if result is None:
            raise RuntimeError("Failed to reload voided sale")
        return result

    async def get(self, venta_id: uuid.UUID) -> Venta:
        """Get a sale with all details."""
        venta = await self.repo.get_with_all(venta_id)
        if not venta:
            raise NotFound(detail=f"Sale {venta_id} not found")
        return venta

    async def list(
        self,
        cliente_id: uuid.UUID | None = None,
        sucursal_id: uuid.UUID | None = None,
        estado: str | None = None,
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[Venta], int]:
        """List sales with optional filters."""
        return await self.repo.search(
            cliente_id=cliente_id,
            sucursal_id=sucursal_id,
            estado=estado,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
            skip=skip,
            limit=limit,
        )
