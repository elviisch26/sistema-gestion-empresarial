"""Tests for auth endpoints: login, refresh, change-password, current-user."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_login_valid_credentials(async_client: AsyncClient, test_user_id: str):
    """Valid credentials → 200 + access + refresh tokens."""
    payload = {"email": "test@sge-test.example", "password": "test1234"}
    resp = await async_client.post("/api/v1/auth/login", json=payload)

    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


async def test_login_wrong_password(async_client: AsyncClient, test_user_id: str):
    """Wrong password → 401."""
    payload = {"email": "test@sge-test.example", "password": "wrongpass"}
    resp = await async_client.post("/api/v1/auth/login", json=payload)

    assert resp.status_code == 401
    data = resp.json()
    assert "detail" in data


async def test_login_nonexistent_user(async_client: AsyncClient):
    """Non-existent email → 401."""
    payload = {"email": "nobody@nonexistent.example", "password": "test1234"}
    resp = await async_client.post("/api/v1/auth/login", json=payload)

    assert resp.status_code == 401


async def test_refresh_token(async_client: AsyncClient, test_user_id: str):
    """Valid refresh token → 200 + new token pair."""
    # First login to get tokens
    login_resp = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "test@sge-test.example", "password": "test1234"},
    )
    tokens = login_resp.json()
    refresh_token = tokens["refresh_token"]

    # Refresh
    resp = await async_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


async def test_refresh_invalid_token(async_client: AsyncClient):
    """Invalid refresh token → 401."""
    resp = await async_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "this.is.invalid"},
    )
    assert resp.status_code == 401


async def test_change_password_success(
    async_client: AsyncClient, test_user_id: str, auth_headers: dict
):
    """Correct current password → 200."""
    resp = await async_client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "test1234", "new_password": "newpass123"},
        headers=auth_headers,
    )
    assert resp.status_code == 200

    # Verify new password works
    login_resp = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "test@sge-test.example", "password": "newpass123"},
    )
    assert login_resp.status_code == 200


async def test_change_password_wrong_current(
    async_client: AsyncClient, test_user_id: str, auth_headers: dict
):
    """Wrong current password → 403."""
    resp = await async_client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "wrong", "new_password": "newpass123"},
        headers=auth_headers,
    )
    assert resp.status_code == 403


async def test_change_password_no_auth(async_client: AsyncClient):
    """No token → 401."""
    resp = await async_client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "test1234", "new_password": "newpass123"},
    )
    assert resp.status_code == 401


async def test_me_valid_token(
    async_client: AsyncClient, test_user_id: str, auth_headers: dict
):
    """Valid token → 200 + profile with roles and nested permissions."""
    resp = await async_client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == test_user_id
    assert data["email"] == "test@sge-test.example"
    assert data["username"] == "testadmin"
    assert data["nombre"] == "Test"
    assert data["apellido"] == "Admin"
    assert data["activo"] is True
    assert len(data["roles"]) == 1
    role = data["roles"][0]
    assert role["nombre"] == "Admin"
    assert len(role["permissions"]) >= 1
    for perm in role["permissions"]:
        assert set(perm.keys()) == {"id", "codename", "nombre", "modulo"}
    codenames = {p["codename"] for p in role["permissions"]}
    assert "usuarios.list" in codenames


async def test_me_no_token(async_client: AsyncClient):
    """No token → 401."""
    resp = await async_client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_me_invalid_token(async_client: AsyncClient):
    """Invalid token → 401."""
    resp = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"},
    )
    assert resp.status_code == 401
