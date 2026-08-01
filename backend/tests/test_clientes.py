"""Tests for Clients CRUD, uniqueness, and RBAC."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_list_clientes(async_client: AsyncClient, auth_headers: dict, test_cliente_id: str):
    """GET /clientes returns paginated list."""
    resp = await async_client.get("/api/v1/clientes", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1


async def test_list_clientes_requires_auth(async_client: AsyncClient):
    """No auth → 401."""
    resp = await async_client.get("/api/v1/clientes")
    assert resp.status_code == 401


async def test_create_cliente(
    async_client: AsyncClient, auth_headers: dict, test_branch_id: str
):
    """POST /clientes creates a new client."""
    payload = {
        "nombre": "Nuevo Cliente",
        "email": "nuevo@test.local",
        "telefono": "222222222",
        "tipo_doc": "DNI",
        "num_doc": "87654321",
        "sucursal_id": test_branch_id,
    }
    resp = await async_client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre"] == "Nuevo Cliente"


async def test_create_cliente_without_sucursal_resolves_default(
    async_client: AsyncClient, auth_headers: dict, test_default_branch_id: str
):
    """POST /clientes without sucursal_id resolves the seeded default branch."""
    payload = {
        "nombre": "Cliente Sin Sucursal",
        "email": "sin-sucursal@test.local",
        "tipo_doc": "DNI",
        "num_doc": "87654322",
    }
    resp = await async_client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre"] == "Cliente Sin Sucursal"
    assert data["sucursal_id"] == test_default_branch_id


async def test_create_cliente_without_sucursal_no_default_branch(
    async_client: AsyncClient, auth_headers: dict, test_branch_id: str
):
    """POST /clientes without sucursal_id and no 'Sucursal Principal' → 400."""
    payload = {
        "nombre": "Sin Sucursal",
        "tipo_doc": "DNI",
        "num_doc": "87654323",
    }
    resp = await async_client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    assert resp.status_code == 400


async def test_create_cliente_duplicate_document(
    async_client: AsyncClient, auth_headers: dict, test_branch_id: str, test_cliente_id: str
):
    """Same tipo_doc+num_doc → 409."""
    payload = {
        "nombre": "Duplicado",
        "tipo_doc": "DNI",
        "num_doc": "12345678",
        "sucursal_id": test_branch_id,
    }
    resp = await async_client.post("/api/v1/clientes", json=payload, headers=auth_headers)
    assert resp.status_code == 409


async def test_get_cliente(async_client: AsyncClient, auth_headers: dict, test_cliente_id: str):
    """GET /clientes/{id} returns client details."""
    resp = await async_client.get(f"/api/v1/clientes/{test_cliente_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["nombre"] == "Cliente Test"


async def test_update_cliente(async_client: AsyncClient, auth_headers: dict, test_cliente_id: str):
    """PUT /clientes/{id} updates client."""
    resp = await async_client.put(
        f"/api/v1/clientes/{test_cliente_id}",
        json={"nombre": "Cliente Updated"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["nombre"] == "Cliente Updated"


async def test_delete_cliente(async_client: AsyncClient, auth_headers: dict, test_cliente_id: str):
    """DELETE /clientes/{id} deactivates client."""
    resp = await async_client.delete(f"/api/v1/clientes/{test_cliente_id}", headers=auth_headers)
    assert resp.status_code == 200
    # Verify client was deactivated by fetching it
    get_resp = await async_client.get(f"/api/v1/clientes/{test_cliente_id}", headers=auth_headers)
    assert get_resp.json()["activo"] is False
