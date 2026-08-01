"""Tests for Roles CRUD and RBAC enforcement."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_list_roles(async_client: AsyncClient, auth_headers: dict, admin_role_id: str):
    """GET /roles returns role list."""
    resp = await async_client.get("/api/v1/roles", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


async def test_list_roles_requires_auth(async_client: AsyncClient):
    """No auth → 401."""
    resp = await async_client.get("/api/v1/roles")
    assert resp.status_code == 401


async def test_create_role(async_client: AsyncClient, auth_headers: dict):
    """POST /roles creates a new role."""
    payload = {
        "nombre": "TestRole",
        "descripcion": "A test role",
    }
    resp = await async_client.post("/api/v1/roles", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["nombre"] == "TestRole"


async def test_create_role_duplicate(async_client: AsyncClient, auth_headers: dict, admin_role_id: str):
    """Duplicate role name → 409."""
    payload = {"nombre": "Admin", "descripcion": "Duplicate admin"}
    resp = await async_client.post("/api/v1/roles", json=payload, headers=auth_headers)
    assert resp.status_code == 409


async def test_get_role(async_client: AsyncClient, auth_headers: dict, admin_role_id: str):
    """GET /roles/{id} returns role with permissions."""
    resp = await async_client.get(f"/api/v1/roles/{admin_role_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Admin"


async def test_update_role(async_client: AsyncClient, auth_headers: dict, admin_role_id: str):
    """PUT /roles/{id} updates role."""
    resp = await async_client.put(
        f"/api/v1/roles/{admin_role_id}",
        json={"nombre": "AdminUpdated", "descripcion": "Updated desc"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["nombre"] == "AdminUpdated"


async def test_sync_permissions(
    async_client: AsyncClient, auth_headers: dict, admin_role_id: str, test_permission_ids: dict[str, str]
):
    """PUT /roles/{id}/permissions syncs permission matrix."""
    perm_ids = [
        test_permission_ids["usuarios.list"],
        test_permission_ids["dashboard.view"],
    ]
    resp = await async_client.put(
        f"/api/v1/roles/{admin_role_id}/permissions",
        json={"permission_ids": perm_ids},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    codenames = {p["codename"] for p in data["permissions"]}
    assert codenames == {"usuarios.list", "dashboard.view"}


async def test_list_permisos(async_client: AsyncClient, auth_headers: dict):
    """GET /permisos returns all permissions."""
    resp = await async_client.get("/api/v1/roles/permisos", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
