"""Tests for Inventory: stock CRUD, adjustments, low-stock alerts, movement audit."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_list_stock(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """GET /inventario returns stock list."""
    resp = await async_client.get("/api/v1/inventario", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


async def test_stock_requires_auth(async_client: AsyncClient):
    """No auth → 401."""
    resp = await async_client.get("/api/v1/inventario")
    assert resp.status_code == 401


async def test_bajo_stock(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """GET /inventario/bajo-stock returns low-stock items."""
    resp = await async_client.get("/api/v1/inventario/bajo-stock", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


async def test_ajustar_stock_positive(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """POST /inventario/ajustar increases stock (positive cantidad)."""
    payload = {
        "producto_id": test_stock_data["producto_id"],
        "sucursal_id": test_stock_data["sucursal_id"],
        "cantidad": 10,
        "motivo": "Test adjustment",
    }
    resp = await async_client.post(
        "/api/v1/inventario/ajustar", json=payload, headers=auth_headers
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["cantidad"] >= 60  # was 50, added 10


async def test_ajustar_stock_without_sucursal_resolves_default(
    async_client: AsyncClient,
    auth_headers: dict,
    test_producto_id: str,
    test_default_branch_id: str,
):
    """POST /inventario/ajustar without sucursal_id resolves default branch."""
    payload = {
        "producto_id": test_producto_id,
        "cantidad": 10,
        "motivo": "Default branch adjustment",
    }
    resp = await async_client.post(
        "/api/v1/inventario/ajustar", json=payload, headers=auth_headers
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["sucursal_id"] == test_default_branch_id
    assert data["cantidad"] == 10  # fresh stock record created on default branch


async def test_ajustar_stock_negative(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """POST /inventario/ajustar decreases stock (negative cantidad)."""
    payload = {
        "producto_id": test_stock_data["producto_id"],
        "sucursal_id": test_stock_data["sucursal_id"],
        "cantidad": -5,
        "motivo": "Test removal",
    }
    resp = await async_client.post(
        "/api/v1/inventario/ajustar", json=payload, headers=auth_headers
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["cantidad"] == 45  # was 50, removed 5


async def test_ajustar_insufficient_stock(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """Adjust with insufficient stock → 400."""
    payload = {
        "producto_id": test_stock_data["producto_id"],
        "sucursal_id": test_stock_data["sucursal_id"],
        "cantidad": -999,
        "motivo": "Should fail",
    }
    resp = await async_client.post(
        "/api/v1/inventario/ajustar", json=payload, headers=auth_headers
    )
    assert resp.status_code == 400


async def test_movimientos_list(
    async_client: AsyncClient,
    auth_headers: dict,
    test_stock_data: dict,
):
    """GET /inventario/movimientos returns movement history."""
    resp = await async_client.get("/api/v1/inventario/movimientos", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
