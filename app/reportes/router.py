"""Router for report download endpoints — CSV / XLSX export."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import require_permission
from app.reportes.service import ReporteService

router = APIRouter()

MEDIA_TYPES = {
    "csv": "text/csv; charset=utf-8",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


@router.get("/ventas")
async def reporte_ventas(
    _: dict = Depends(require_permission("reportes.view")),
    db: AsyncSession = Depends(get_db),
    formato: str = Query("csv", pattern="^(csv|xlsx)$"),
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    sucursal_id: str | None = Query(None),
):
    """Download a sales report in CSV or XLSX format."""
    service = ReporteService(db)
    suffix, content = await service.reporte_ventas(
        formato=formato,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta,
        sucursal_id=sucursal_id,
    )
    return Response(
        content=content if isinstance(content, bytes) else content.encode("utf-8"),
        media_type=MEDIA_TYPES[formato],
        headers={"Content-Disposition": f'attachment; filename="reporte-{suffix}"'},
    )


@router.get("/inventario")
async def reporte_inventario(
    _: dict = Depends(require_permission("reportes.view")),
    db: AsyncSession = Depends(get_db),
    formato: str = Query("csv", pattern="^(csv|xlsx)$"),
    sucursal_id: str | None = Query(None),
):
    """Download an inventory report in CSV or XLSX format."""
    service = ReporteService(db)
    suffix, content = await service.reporte_inventario(
        formato=formato,
        sucursal_id=sucursal_id,
    )
    return Response(
        content=content if isinstance(content, bytes) else content.encode("utf-8"),
        media_type=MEDIA_TYPES[formato],
        headers={"Content-Disposition": f'attachment; filename="reporte-{suffix}"'},
    )


@router.get("/clientes")
async def reporte_clientes(
    _: dict = Depends(require_permission("reportes.view")),
    db: AsyncSession = Depends(get_db),
    formato: str = Query("csv", pattern="^(csv|xlsx)$"),
    sucursal_id: str | None = Query(None),
):
    """Download a client report in CSV or XLSX format."""
    service = ReporteService(db)
    suffix, content = await service.reporte_clientes(
        formato=formato,
        sucursal_id=sucursal_id,
    )
    return Response(
        content=content if isinstance(content, bytes) else content.encode("utf-8"),
        media_type=MEDIA_TYPES[formato],
        headers={"Content-Disposition": f'attachment; filename="reporte-{suffix}"'},
    )
