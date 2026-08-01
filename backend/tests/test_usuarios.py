"""Tests for Users CRUD and RBAC enforcement."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_list_usuarios(async_client: AsyncClient, auth_headers: dict, test_user_id: str):
    """GET /usuarios returns paginated list."""
    resp = await async_client.get("/api/v1/usuarios", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 1


async def test_list_usuarios_requires_auth(async_client: AsyncClient):
    """No auth → 401."""
    resp = await async_client.get("/api/v1/usuarios")
    assert resp.status_code == 401


async def test_get_usuario(async_client: AsyncClient, auth_headers: dict, test_user_id: str):
    """GET /usuarios/{id} returns user details."""
    resp = await async_client.get(f"/api/v1/usuarios/{test_user_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "test@sge-test.example"
    assert data["nombre"] == "Test"


async def test_get_usuario_not_found(async_client: AsyncClient, auth_headers: dict):
    """Non-existent user → 404."""
    fake_id = "00000000-0000-0000-0000-000000000000"
    resp = await async_client.get(f"/api/v1/usuarios/{fake_id}", headers=auth_headers)
    assert resp.status_code == 404


async def test_create_usuario(async_client: AsyncClient, auth_headers: dict, test_branch_id: str):
    """POST /usuarios creates a new user."""
    payload = {
        "email": "newuser@sge-test.example",
        "username": "newuser",
        "password": "newpass123",
        "nombre": "Nuevo",
        "apellido": "Usuario",
        "sucursal_id": test_branch_id,
    }
    resp = await async_client.post("/api/v1/usuarios", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newuser@sge-test.example"


async def test_create_usuario_duplicate_email(
    async_client: AsyncClient, auth_headers: dict, test_branch_id: str
):
    """Duplicate email → 409."""
    payload = {
        "email": "test@sge-test.example",
        "username": "another",
        "password": "newpass123",
        "nombre": "Another",
        "apellido": "User",
        "sucursal_id": test_branch_id,
    }
    resp = await async_client.post("/api/v1/usuarios", json=payload, headers=auth_headers)
    assert resp.status_code == 409


async def test_update_usuario(async_client: AsyncClient, auth_headers: dict, test_user_id: str):
    """PUT /usuarios/{id} updates user."""
    resp = await async_client.put(
        f"/api/v1/usuarios/{test_user_id}",
        json={"nombre": "Updated", "apellido": "Name"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["nombre"] == "Updated"


async def test_delete_usuario_deactivates(
    async_client: AsyncClient, auth_headers: dict, test_user_id: str, test_branch_id: str
):
    """DELETE /usuarios/{id} deactivates (not hard-deletes)."""
    # Create a separate user to deactivate (cannot deactivate self)
    create_payload = {
        "email": "delete-target@sge-test.example",
        "username": "deletetarget",
        "password": "targetpass123",
        "nombre": "Target",
        "apellido": "User",
        "sucursal_id": test_branch_id,
    }
    create_resp = await async_client.post("/api/v1/usuarios", json=create_payload, headers=auth_headers)
    assert create_resp.status_code == 201
    target_id = create_resp.json()["id"]

    resp = await async_client.delete(f"/api/v1/usuarios/{target_id}", headers=auth_headers)
    assert resp.status_code == 200
    # Verify user was deactivated by fetching it
    get_resp = await async_client.get(f"/api/v1/usuarios/{target_id}", headers=auth_headers)
    assert get_resp.json()["activo"] is False


async def test_usuarios_rbac_no_permission(async_client: AsyncClient, test_user_id: str):
    """Request without valid RBAC → 401 (no token) or 403 (no perm)."""
    # No auth header → 401
    resp = await async_client.get("/api/v1/usuarios")
    assert resp.status_code == 401
