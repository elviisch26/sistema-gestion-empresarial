"""Service layer for report generation — CSV and XLSX builders."""

from __future__ import annotations

import csv
import io
from collections.abc import Sequence
from datetime import date
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def _build_xlsx(headers: list[str], rows: list[list[str]]) -> bytes:
    """Build an XLSX workbook from headers and rows, return as bytes."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte"

    # Header row
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")

    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill

    # Data rows
    for row_idx, row in enumerate(rows, 2):
        for col_idx, val in enumerate(row, 1):
            ws.cell(row=row_idx, column=col_idx, value=val)

    # Auto-width columns
    for col_idx in range(1, len(headers) + 1):
        col_letter = get_column_letter(col_idx)
        max_len = max(
            len(str(headers[col_idx - 1])),
            max((len(str(r[col_idx - 1])) for r in rows), default=0),
        )
        ws.column_dimensions[col_letter].width = min(max_len + 3, 50)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.getvalue()


def _build_csv(headers: list[str], rows: list[list[str]]) -> str:
    """Build a CSV string from headers and rows."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


class ReporteService:
    """Generate CSV / XLSX reports for sales, inventory, and clients."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _query_to_rows(
        self, sql: str, params: dict[str, Any] | None = None
    ) -> tuple[list[str], list[list[str]]]:
        """Execute *sql*, return (headers, rows) with string-ified values."""
        result = await self.db.execute(text(sql), params or {})
        headers = list(result.keys())
        rows = [[str(c) if c is not None else "" for c in row] for row in result.fetchall()]
        return headers, rows

    async def reporte_ventas(
        self,
        formato: str = "csv",
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
        sucursal_id: str | None = None,
    ) -> tuple[str, bytes | str]:
        """Sales report with optional date/branch filtering.

        Returns (filename_suffix, content).
        """
        where = ["v.estado = 'completada'"]
        params: dict = {}
        if fecha_desde:
            where.append("v.created_at >= :desde")
            params["desde"] = fecha_desde
        if fecha_hasta:
            where.append("v.created_at <= :hasta")
            params["hasta"] = fecha_hasta
        if sucursal_id:
            where.append("v.sucursal_id = :sid")
            params["sid"] = sucursal_id

        w = " AND ".join(where) if where else "1=1"
        sql = f"""
            SELECT v.id, v.created_at, c.nombre AS cliente,
                   c.tipo_doc || ' ' || c.num_doc AS documento,
                   v.total, v.iva_total,
                   s.nombre AS sucursal
            FROM ventas v
            JOIN clientes c ON c.id = v.cliente_id
            JOIN sucursales s ON s.id = v.sucursal_id
            WHERE {w}
            ORDER BY v.created_at DESC
        """
        headers, rows = await self._query_to_rows(sql, params)
        return self._build(formato, headers, rows, "ventas")

    async def reporte_inventario(
        self,
        formato: str = "csv",
        sucursal_id: str | None = None,
    ) -> tuple[str, bytes | str]:
        """Inventory report with optional branch filter."""
        where: list[str] = []
        params: dict = {}
        if sucursal_id:
            where.append("i.sucursal_id = :sid")
            params["sid"] = sucursal_id

        w = " AND ".join(where) if where else "1=1"
        sql = f"""
            SELECT i.id, p.nombre AS producto, p.codigo_sku AS sku,
                   i.cantidad, i.stock_minimo,
                   s.nombre AS sucursal
            FROM inventario i
            JOIN productos p ON p.id = i.producto_id
            JOIN sucursales s ON s.id = i.sucursal_id
            WHERE {w}
            ORDER BY s.nombre, p.nombre
        """
        headers, rows = await self._query_to_rows(sql, params)
        return self._build(formato, headers, rows, "inventario")

    async def reporte_clientes(
        self,
        formato: str = "csv",
        sucursal_id: str | None = None,
    ) -> tuple[str, bytes | str]:
        """Client report with optional branch filter."""
        where: list[str] = ["c.activo = true"]
        params: dict = {}
        if sucursal_id:
            where.append("c.sucursal_id = :sid")
            params["sid"] = sucursal_id

        w = " AND ".join(where) if where else "1=1"
        sql = f"""
            SELECT c.id, c.nombre, c.tipo_doc || ' ' || c.num_doc AS documento,
                   c.email, c.telefono,
                   s.nombre AS sucursal
            FROM clientes c
            JOIN sucursales s ON s.id = c.sucursal_id
            WHERE {w}
            ORDER BY c.nombre
        """
        headers, rows = await self._query_to_rows(sql, params)
        return self._build(formato, headers, rows, "clientes")

    def _build(
        self, formato: str, headers: list[str], rows: list[list[str]], prefix: str
    ) -> tuple[str, bytes | str]:
        """Build CSV or XLSX content."""
        if formato == "xlsx":
            content = _build_xlsx(headers, rows)
            suffix = f"{prefix}.xlsx"
        else:
            content = _build_csv(headers, rows)
            suffix = f"{prefix}.csv"
        return suffix, content
