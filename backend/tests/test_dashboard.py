"""Tests for Dashboard endpoints — KPI cache, trends, top products."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_dashboard_kpi(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /dashboard/kpi returns KPI structure with zero values.

    When no sales exist, KPIs return 0 / 0.0, not null.
    """
    resp = await async_client.get("/api/v1/dashboard/kpi", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "ventas_hoy" in data
    assert "ventas_mes" in data
    assert "ventas_anio" in data
    assert "total_clientes" in data
    assert "total_productos" in data
    assert "stock_bajo" in data
    # All values should be numeric (not None)
    assert isinstance(data["ventas_hoy"], (int, float))
    assert isinstance(data["total_clientes"], (int, float))
    assert isinstance(data["stock_bajo"], (int, float))


async def test_dashboard_kpi_requires_auth(async_client: AsyncClient):
    """No auth → 401."""
    resp = await async_client.get("/api/v1/dashboard/kpi")
    assert resp.status_code == 401


async def test_dashboard_tendencias(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /dashboard/tendencias returns trend data."""
    resp = await async_client.get(
        "/api/v1/dashboard/tendencias?agrupacion=daily&dias=7",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


async def test_dashboard_top_productos(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /dashboard/top-productos returns empty list when no sales."""
    resp = await async_client.get(
        "/api/v1/dashboard/top-productos?limite=5&orden=cantidad",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


async def test_dashboard_kpi_with_sales_data(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """KPI reflects sales data after a sale is created."""
    # Create a sale first
    payload = {
        "cliente_id": test_cliente_id,
        "sucursal_id": test_stock_data["sucursal_id"],
        "items": [
            {
                "producto_id": test_stock_data["producto_id"],
                "cantidad": 1,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [{"monto": 121.00, "metodo_pago": "efectivo"}],
    }
    await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)

    # Check KPI
    resp = await async_client.get("/api/v1/dashboard/kpi", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["ventas_hoy_count"] >= 1
    assert float(data["ventas_hoy"]) >= 100.00
