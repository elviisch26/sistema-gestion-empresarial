"""Service layer for dashboard KPI queries, sales trends, and top products."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import and_, extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clientes.models import Cliente
from app.inventario.models import Inventario
from app.productos.models import Producto
from app.ventas.models import DetalleVenta, Venta


class DashboardService:
    """Aggregate queries for the executive dashboard.

    Uses SQLAlchemy ORM expressions so queries are dialect-agnostic
    (works with both PostgreSQL and SQLite).
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_kpi(self, sucursal_id: str | None = None) -> dict[str, Any]:
        """Return KPI aggregates: today/month/year sales, counts, low-stock.

        All values return as float (or 0.0), never None.
        """
        # ── Ventas hoy ───────────────────────────────────────────────
        stmt = select(
            func.coalesce(func.sum(Venta.total), 0).label("total"),
            func.count().label("count"),
        ).where(
            Venta.estado == "completada",
            func.date(Venta.created_at) == func.current_date(),
        )
        if sucursal_id:
            stmt = stmt.where(Venta.sucursal_id == sucursal_id)
        row = (await self.db.execute(stmt)).fetchone()
        ventas_hoy = float(row.total) if row else 0.0
        count_hoy = row.count if row else 0

        # ── Ventas este mes ──────────────────────────────────────────
        stmt = select(
            func.coalesce(func.sum(Venta.total), 0).label("total"),
            func.count().label("count"),
        ).where(
            Venta.estado == "completada",
            extract("year", Venta.created_at) == extract("year", func.now()),
            extract("month", Venta.created_at) == extract("month", func.now()),
        )
        if sucursal_id:
            stmt = stmt.where(Venta.sucursal_id == sucursal_id)
        row = (await self.db.execute(stmt)).fetchone()
        ventas_mes = float(row.total) if row else 0.0
        count_mes = row.count if row else 0

        # ── Ventas este año ──────────────────────────────────────────
        stmt = select(
            func.coalesce(func.sum(Venta.total), 0).label("total"),
        ).where(
            Venta.estado == "completada",
            extract("year", Venta.created_at) == extract("year", func.now()),
        )
        if sucursal_id:
            stmt = stmt.where(Venta.sucursal_id == sucursal_id)
        row = (await self.db.execute(stmt)).fetchone()
        ventas_anio = float(row.total) if row else 0.0

        # ── Total clientes activos ───────────────────────────────────
        row = await self.db.execute(
            select(func.count()).where(Cliente.activo == True)  # noqa: E712
        )
        total_clientes = row.scalar() or 0

        # ── Total productos activos ───────────────────────────────────
        row = await self.db.execute(
            select(func.count()).where(Producto.activo == True)  # noqa: E712
        )
        total_productos = row.scalar() or 0

        # ── Stock bajo ────────────────────────────────────────────────
        stmt = select(func.count()).where(
            Inventario.cantidad <= Inventario.stock_minimo
        )
        if sucursal_id:
            stmt = stmt.where(Inventario.sucursal_id == sucursal_id)
        row = await self.db.execute(stmt)
        stock_bajo = row.scalar() or 0

        return {
            "ventas_hoy": ventas_hoy,
            "ventas_hoy_count": count_hoy,
            "ventas_mes": ventas_mes,
            "ventas_mes_count": count_mes,
            "ventas_anio": ventas_anio,
            "total_clientes": total_clientes,
            "total_productos": total_productos,
            "stock_bajo": stock_bajo,
        }

    async def get_tendencias(
        self,
        agrupacion: str = "daily",
        dias: int = 30,
        sucursal_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return sales trends grouped by *agrupacion* (daily|weekly|monthly).

        Each entry: ``{periodo, total, count}``.
        """
        cutoff = datetime.now() - timedelta(days=dias)

        # Build the grouping expression based on aggregation interval
        if agrupacion == "daily":
            periodo_expr = func.date(Venta.created_at).label("periodo")
        elif agrupacion == "weekly":
            periodo_expr = func.concat(
                extract("year", Venta.created_at), "-W",
                func.printf("%02d", extract("week", Venta.created_at)),
            ).label("periodo")
        else:  # monthly
            periodo_expr = func.concat(
                extract("year", Venta.created_at), "-",
                func.printf("%02d", extract("month", Venta.created_at)),
            ).label("periodo")

        stmt = (
            select(
                periodo_expr,
                func.coalesce(func.sum(Venta.total), 0).label("total"),
                func.count().label("count"),
            )
            .where(
                Venta.estado == "completada",
                Venta.created_at >= cutoff,
            )
            .group_by("periodo")
            .order_by("periodo")
        )
        if sucursal_id:
            stmt = stmt.where(Venta.sucursal_id == sucursal_id)

        rows = await self.db.execute(stmt)

        return [
            {
                "periodo": str(r.periodo),
                "total": float(r.total),
                "count": r.count,
            }
            for r in rows.fetchall()
        ]

    async def get_top_productos(
        self,
        limite: int = 10,
        orden: str = "cantidad",
        sucursal_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return top-selling products ranked by *orden* (cantidad|ingresos).

        Filters by completed sales, optionally by branch.
        """
        order_by = (
            [func.sum(DetalleVenta.cantidad).desc(), func.sum(DetalleVenta.subtotal).desc()]
            if orden == "cantidad"
            else [func.sum(DetalleVenta.subtotal).desc(), func.sum(DetalleVenta.cantidad).desc()]
        )

        stmt = (
            select(
                Producto.id.label("producto_id"),
                Producto.nombre.label("producto_nombre"),
                Producto.codigo_sku.label("sku"),
                func.sum(DetalleVenta.cantidad).label("total_vendido"),
                func.coalesce(func.sum(DetalleVenta.subtotal), 0).label("ingresos_totales"),
            )
            .join(DetalleVenta, DetalleVenta.producto_id == Producto.id)
            .join(Venta, Venta.id == DetalleVenta.venta_id)
            .where(Venta.estado == "completada")
            .group_by(Producto.id, Producto.nombre, Producto.codigo_sku)
            .order_by(*order_by)
            .limit(limite)
        )
        if sucursal_id:
            stmt = stmt.where(Venta.sucursal_id == sucursal_id)

        rows = await self.db.execute(stmt)

        return [
            {
                "producto_id": str(r.producto_id),
                "producto_nombre": r.producto_nombre,
                "sku": r.sku,
                "total_vendido": r.total_vendido,
                "ingresos_totales": float(r.ingresos_totales),
            }
            for r in rows.fetchall()
        ]
