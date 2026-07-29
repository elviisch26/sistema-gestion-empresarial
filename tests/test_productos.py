"""Tests for Products CRUD, IVA math, uniqueness, and RBAC."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_list_productos(async_client: AsyncClient, auth_headers: dict, test_producto_id: str):
    """GET /productos returns paginated list."""
    resp = await async_client.get("/api/v1/productos", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1


async def test_create_producto(
    async_client: AsyncClient, auth_headers: dict, test_categoria_id: str
):
    """POST /productos creates a new product with IVA breakdown."""
    payload = {
        "codigo_sku": "NEW-SKU-001",
        "nombre": "Producto Nuevo",
        "precio": 200.00,
        "iva_porcentaje": 10.50,
        "categoria_id": test_categoria_id,
    }
    resp = await async_client.post("/api/v1/productos", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["codigo_sku"] == "NEW-SKU-001"
    assert data["nombre"] == "Producto Nuevo"


async def test_create_producto_duplicate_sku(
    async_client: AsyncClient, auth_headers: dict, test_categoria_id: str, test_producto_id: str
):
    """Duplicate SKU → 409."""
    payload = {
        "codigo_sku": "TEST-SKU-001",
        "nombre": "Duplicado",
        "precio": 150.00,
        "iva_porcentaje": 21.00,
        "categoria_id": test_categoria_id,
    }
    resp = await async_client.post("/api/v1/productos", json=payload, headers=auth_headers)
    assert resp.status_code == 409


async def test_get_producto(async_client: AsyncClient, auth_headers: dict, test_producto_id: str):
    """GET /productos/{id} returns product with IVA breakdown."""
    resp = await async_client.get(f"/api/v1/productos/{test_producto_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Producto Test"
    # IVA breakdown is nested in iva_breakdown field
    assert "iva_breakdown" in data
    assert data["iva_breakdown"]["base"] > 0
    assert data["iva_breakdown"]["iva_amount"] > 0
    assert data["iva_breakdown"]["total"] > 0


async def test_update_producto(async_client: AsyncClient, auth_headers: dict, test_producto_id: str):
    """PUT /productos/{id} updates product."""
    resp = await async_client.put(
        f"/api/v1/productos/{test_producto_id}",
        json={"nombre": "Producto Modificado", "precio": 250.00},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Producto Modificado"


async def test_delete_producto(async_client: AsyncClient, auth_headers: dict, test_producto_id: str):
    """DELETE /productos/{id} deactivates product."""
    resp = await async_client.delete(
        f"/api/v1/productos/{test_producto_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    # Verify product was deactivated by fetching it
    get_resp = await async_client.get(f"/api/v1/productos/{test_producto_id}", headers=auth_headers)
    assert get_resp.json()["activo"] is False


async def test_get_categorias(async_client: AsyncClient, auth_headers: dict, test_categoria_id: str):
    """GET /categorias returns category list."""
    resp = await async_client.get("/api/v1/productos/categorias", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
