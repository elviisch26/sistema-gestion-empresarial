"""Tests for Report endpoints — CSV and XLSX content type and structure."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_reporte_ventas_csv(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/ventas?formato=csv returns CSV with proper content-type."""
    resp = await async_client.get(
        "/api/v1/reportes/ventas?formato=csv",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv; charset=utf-8"
    assert "Content-Disposition" in resp.headers
    assert "reporte-ventas.csv" in resp.headers["content-disposition"]


async def test_reporte_ventas_xlsx(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/ventas?formato=xlsx returns XLSX with proper content-type."""
    resp = await async_client.get(
        "/api/v1/reportes/ventas?formato=xlsx",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    content_type = resp.headers["content-type"]
    assert "spreadsheetml" in content_type or "xlsx" in content_type
    assert "reporte-ventas.xlsx" in resp.headers["content-disposition"]


async def test_reporte_inventario_csv(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/inventario?formato=csv returns CSV."""
    resp = await async_client.get(
        "/api/v1/reportes/inventario?formato=csv",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv; charset=utf-8"
    assert "reporte-inventario.csv" in resp.headers["content-disposition"]


async def test_reporte_inventario_xlsx(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/inventario?formato=xlsx returns XLSX."""
    resp = await async_client.get(
        "/api/v1/reportes/inventario?formato=xlsx",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert "spreadsheetml" in resp.headers["content-type"]
    assert "reporte-inventario.xlsx" in resp.headers["content-disposition"]


async def test_reporte_clientes_csv(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/clientes?formato=csv returns CSV."""
    resp = await async_client.get(
        "/api/v1/reportes/clientes?formato=csv",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "text/csv; charset=utf-8"
    assert "reporte-clientes.csv" in resp.headers["content-disposition"]


async def test_reporte_clientes_xlsx(
    async_client: AsyncClient,
    auth_headers: dict,
):
    """GET /reportes/clientes?formato=xlsx returns XLSX."""
    resp = await async_client.get(
        "/api/v1/reportes/clientes?formato=xlsx",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert "spreadsheetml" in resp.headers["content-type"]
    assert "reporte-clientes.xlsx" in resp.headers["content-disposition"]


async def test_reporte_requires_auth(async_client: AsyncClient):
    """No auth → 401 for report endpoints."""
    resp = await async_client.get("/api/v1/reportes/ventas?formato=csv")
    assert resp.status_code == 401

    resp = await async_client.get("/api/v1/reportes/inventario?formato=csv")
    assert resp.status_code == 401

    resp = await async_client.get("/api/v1/reportes/clientes?formato=csv")
    assert resp.status_code == 401
