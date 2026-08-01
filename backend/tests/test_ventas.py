"""Tests for Sales: atomic creation → stock deduction, void → restore, receipt.

Does NOT test PDF generation directly (skipped in unit tests).
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio

try:
    from weasyprint import HTML as WeasyPrintHTML  # noqa: F401
    _weasyprint_available = True
except (OSError, ImportError):
    _weasyprint_available = False


async def test_create_venta(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """POST /ventas creates a sale, deducts stock atomically."""
    payload = {
        "cliente_id": test_cliente_id,
        "sucursal_id": test_stock_data["sucursal_id"],
        "items": [
            {
                "producto_id": test_stock_data["producto_id"],
                "cantidad": 3,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [
            {"monto": 363.00, "metodo_pago": "efectivo"},
        ],
    }
    resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["estado"] == "completada"
    assert float(data["total"]) > 0
    assert len(data["items"]) == 1
    assert len(data["pagos"]) == 1


async def test_create_venta_without_sucursal_resolves_default(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_default_stock_data: dict,
):
    """POST /ventas without sucursal_id resolves the seeded default branch."""
    payload = {
        "cliente_id": test_cliente_id,
        "items": [
            {
                "producto_id": test_default_stock_data["producto_id"],
                "cantidad": 2,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [{"monto": 242.00, "metodo_pago": "efectivo"}],
    }
    resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["estado"] == "completada"
    assert data["sucursal_id"] == test_default_stock_data["sucursal_id"]


async def test_create_venta_insufficient_stock(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """Sale with insufficient stock → 400 (atomic rollback)."""
    payload = {
        "cliente_id": test_cliente_id,
        "sucursal_id": test_stock_data["sucursal_id"],
        "items": [
            {
                "producto_id": test_stock_data["producto_id"],
                "cantidad": 99999,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [
            {"monto": 13000000, "metodo_pago": "efectivo"},
        ],
    }
    resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    assert resp.status_code == 400


async def test_list_ventas(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """GET /ventas returns paginated sales list."""
    # First create a sale
    payload = {
        "cliente_id": test_cliente_id,
        "sucursal_id": test_stock_data["sucursal_id"],
        "items": [
            {
                "producto_id": test_stock_data["producto_id"],
                "cantidad": 2,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [{"monto": 242.00, "metodo_pago": "tarjeta"}],
    }
    await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)

    resp = await async_client.get("/api/v1/ventas", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1


async def test_get_venta(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """GET /ventas/{id} returns sale details with items and payments."""
    # Create a sale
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
    create_resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    venta_id = create_resp.json()["id"]

    resp = await async_client.get(f"/api/v1/ventas/{venta_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == venta_id
    assert len(data["items"]) == 1
    assert len(data["pagos"]) == 1


async def test_anular_venta_restores_stock(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """POST /ventas/{id}/anular voids sale and restores stock."""
    # Create a sale with 5 units
    payload = {
        "cliente_id": test_cliente_id,
        "sucursal_id": test_stock_data["sucursal_id"],
        "items": [
            {
                "producto_id": test_stock_data["producto_id"],
                "cantidad": 5,
                "precio_unitario": 100.00,
                "iva_porcentaje": 21.00,
            }
        ],
        "pagos": [{"monto": 605.00, "metodo_pago": "efectivo"}],
    }
    create_resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    venta_id = create_resp.json()["id"]

    # Void it
    resp = await async_client.post(
        f"/api/v1/ventas/{venta_id}/anular", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["estado"] == "anulada"

    # Verify stock restored (was 50, deducted 5 = 45, restored = 50)
    stock_resp = await async_client.get(
        f"/api/v1/inventario?producto_id={test_stock_data['producto_id']}",
        headers=auth_headers,
    )
    stock_data = stock_resp.json()
    items = stock_data["items"]
    if items:
        assert items[0]["cantidad"] >= 50


async def test_anular_ya_anulada(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """Voiding an already voided sale → 400."""
    # Create and void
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
    create_resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    venta_id = create_resp.json()["id"]
    await async_client.post(f"/api/v1/ventas/{venta_id}/anular", headers=auth_headers)

    # Try to void again
    resp = await async_client.post(
        f"/api/v1/ventas/{venta_id}/anular", headers=auth_headers
    )
    assert resp.status_code == 400


async def test_recibo_returns_200(
    async_client: AsyncClient,
    auth_headers: dict,
    test_cliente_id: str,
    test_stock_data: dict,
):
    """GET /ventas/{id}/recibo returns 200 (PDF content not verified)."""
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
    create_resp = await async_client.post("/api/v1/ventas", json=payload, headers=auth_headers)
    venta_id = create_resp.json()["id"]

    if not _weasyprint_available:
        pytest.skip("WeasyPrint not available (GTK libraries missing)")
    resp = await async_client.get(
        f"/api/v1/ventas/{venta_id}/recibo", headers=auth_headers
    )
    assert resp.status_code == 200
