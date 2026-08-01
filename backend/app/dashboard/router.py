"""Router for Dashboard endpoints — KPI (Redis-cached), trends, top products."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from redis.asyncio import Redis as AsyncRedis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import require_permission
from app.dashboard.service import DashboardService

router = APIRouter()

CACHE_TTL = 300  # 5 minutes


async def _get_redis() -> AsyncRedis | None:
    """Create a Redis connection, returning ``None`` if unavailable."""
    try:
        return await AsyncRedis.from_url(
            settings.REDIS_URL, decode_responses=True
        )
    except Exception:
        return None


async def _cache_or_fetch(
    cache_key: str,
    fetch_fn: Any,
    ttl: int = CACHE_TTL,
) -> Any:
    """Try Redis cache first; fall back to *fetch_fn* on miss / failure."""
    redis = await _get_redis()
    if redis is not None:
        try:
            cached = await redis.get(cache_key)
            if cached is not None:
                return json.loads(cached)
        except Exception:
            pass

    data = await fetch_fn()

    if redis is not None:
        try:
            await redis.setex(cache_key, ttl, json.dumps(data, default=str))
        except Exception:
            pass
        finally:
            await redis.close()

    return data


@router.get("/kpi")
async def get_kpi(
    _: dict = Depends(require_permission("dashboard.view")),
    db: AsyncSession = Depends(get_db),
    sucursal_id: str | None = Query(None),
):
    """Return dashboard KPI aggregates (Redis-cached, 5 min TTL).

    KPIs: ventas_hoy, ventas_mes, ventas_anio, total_clientes,
    total_productos, stock_bajo.
    """
    service = DashboardService(db)
    cache_key = f"dashboard:kpi:{sucursal_id or 'all'}"

    async def fetch() -> dict:
        return await service.get_kpi(sucursal_id=sucursal_id)

    return await _cache_or_fetch(cache_key, fetch)


@router.get("/tendencias")
async def get_tendencias(
    _: dict = Depends(require_permission("dashboard.view")),
    db: AsyncSession = Depends(get_db),
    agrupacion: str = Query("daily", pattern="^(daily|weekly|monthly)$"),
    dias: int = Query(30, ge=1, le=365),
    sucursal_id: str | None = Query(None),
):
    """Return sales trends grouped by day / week / month."""
    service = DashboardService(db)
    return await service.get_tendencias(
        agrupacion=agrupacion, dias=dias, sucursal_id=sucursal_id
    )


@router.get("/top-productos")
async def get_top_productos(
    _: dict = Depends(require_permission("dashboard.view")),
    db: AsyncSession = Depends(get_db),
    limite: int = Query(10, ge=1, le=100),
    orden: str = Query("cantidad", pattern="^(cantidad|ingresos)$"),
    sucursal_id: str | None = Query(None),
):
    """Return top-selling products by quantity sold or revenue."""
    service = DashboardService(db)
    return await service.get_top_productos(
        limite=limite, orden=orden, sucursal_id=sucursal_id
    )
