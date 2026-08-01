"""Demo data seeding for the SGE application (idempotent, on-demand).

Populates the database with realistic Argentine demo content: clientes,
categorias, productos, inventario (stock), and ventas spread across the
current year so the dashboard shows meaningful numbers.

Run with::

    python -c "from app.core.seed_demo import seed_demo; import asyncio; asyncio.run(seed_demo())"

Or with force re-seed::

    python -c "from app.core.seed_demo import seed_demo; import asyncio; asyncio.run(seed_demo(force=True))"
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from datetime import datetime, time, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

import app.roles.models  # noqa: F401  (registers the users_roles association table)
from app.auth.models import User
from app.clientes.models import Cliente
from app.core.config import settings
from app.core.database import async_session_factory
from app.inventario.models import Inventario
from app.productos.models import Categoria, Producto
from app.productos.service import calcular_iva
from app.shared.sucursal import DEFAULT_SUCURSAL_NOMBRE, resolve_sucursal_id
from app.ventas.models import Venta
from app.ventas.service import VentaService

logger = logging.getLogger(__name__)

IVA_DEFAULT = 21.00


# ── Demo content ──────────────────────────────────────────────────────


CATEGORIAS: list[dict] = [
    {"nombre": "Periféricos", "descripcion": "Teclados, mouses, webcams y accesorios de entrada."},
    {"nombre": "Monitores", "descripcion": "Monitores y pantallas para escritorio."},
    {"nombre": "Computación", "descripcion": "Notebooks, PCs de escritorio e impresoras."},
    {"nombre": "Conectividad", "descripcion": "Routers, switches y soluciones de red."},
]

# ``stock`` is the INITIAL quantity; sales decrement it afterwards.
PRODUCTOS: list[dict] = [
    {
        "sku": "TEC-001", "nombre": "Teclado Mecánico", "categoria": "Periféricos",
        "descripcion": "Teclado mecánico retroiluminado con switches red y reposamuñecas.",
        "precio": 85000.00, "stock": 12, "stock_minimo": 10,
    },
    {
        "sku": "TEC-002", "nombre": "Teclado Inalámbrico", "categoria": "Periféricos",
        "descripcion": "Teclado inalámbrico slim con conexión Bluetooth y USB.",
        "precio": 45000.00, "stock": 25, "stock_minimo": 6,
    },
    {
        "sku": "MOU-001", "nombre": "Mouse Inalámbrico", "categoria": "Periféricos",
        "descripcion": "Mouse óptico inalámbrico con sensor de alta precisión.",
        "precio": 25000.00, "stock": 40, "stock_minimo": 10,
    },
    {
        "sku": "WEB-001", "nombre": "Webcam HD", "categoria": "Periféricos",
        "descripcion": "Webcam Full HD 1080p con micrófono integrado y clip ajustable.",
        "precio": 55000.00, "stock": 8, "stock_minimo": 8,
    },
    {
        "sku": "HUB-001", "nombre": "Hub USB-C", "categoria": "Periféricos",
        "descripcion": "Hub USB-C de 7 puertos con salida HDMI y lectura de tarjetas.",
        "precio": 40000.00, "stock": 6, "stock_minimo": 6,
    },
    {
        "sku": "MON-001", "nombre": "Monitor 24\"", "categoria": "Monitores",
        "descripcion": "Monitor Full HD de 24 pulgadas con panel IPS y bajo consumo.",
        "precio": 250000.00, "stock": 30, "stock_minimo": 5,
    },
    {
        "sku": "MON-002", "nombre": "Monitor 27\"", "categoria": "Monitores",
        "descripcion": "Monitor 2K de 27 pulgadas con frecuencia de 144 Hz.",
        "precio": 420000.00, "stock": 20, "stock_minimo": 4,
    },
    {
        "sku": "NBK-001", "nombre": "Notebook 15.6\"", "categoria": "Computación",
        "descripcion": "Notebook de 15.6 pulgadas con procesador i5 y 16 GB de RAM.",
        "precio": 890000.00, "stock": 15, "stock_minimo": 3,
    },
    {
        "sku": "PC-001", "nombre": "PC Escritorio", "categoria": "Computación",
        "descripcion": "PC de escritorio con procesador i5, 16 GB de RAM y SSD de 512 GB.",
        "precio": 750000.00, "stock": 12, "stock_minimo": 3,
    },
    {
        "sku": "IMP-001", "nombre": "Impresora Láser", "categoria": "Computación",
        "descripcion": "Impresora láser monocromática con impresión dúplex automática.",
        "precio": 380000.00, "stock": 5, "stock_minimo": 4,
    },
    {
        "sku": "RED-001", "nombre": "Router WiFi 6", "categoria": "Conectividad",
        "descripcion": "Router WiFi 6 de doble banda con puertos Gigabit.",
        "precio": 95000.00, "stock": 18, "stock_minimo": 4,
    },
    {
        "sku": "SW-001", "nombre": "Switch 8 Puertos", "categoria": "Conectividad",
        "descripcion": "Switch Gigabit de 8 puertos con diseño compacto y silencioso.",
        "precio": 65000.00, "stock": 14, "stock_minimo": 4,
    },
]

CLIENTES: list[dict] = [
    {
        "nombre": "María Fernanda López", "tipo_doc": "DNI", "num_doc": "30123456",
        "email": "mflopez@example.com", "telefono": "011-4567-8901",
        "direccion": "Av. Corrientes 1234, Ciudad de Buenos Aires",
    },
    {
        "nombre": "Juan Carlos Pérez", "tipo_doc": "DNI", "num_doc": "28555666",
        "email": "jperez@example.com", "telefono": "011-4455-6677",
        "direccion": "Av. Rivadavia 4567, Ciudad de Buenos Aires",
    },
    {
        "nombre": "Lucía Martínez", "tipo_doc": "DNI", "num_doc": "31222333",
        "email": "lmartinez@example.com", "telefono": "011-4789-0123",
        "direccion": "Calle Florida 890, Ciudad de Buenos Aires",
    },
    {
        "nombre": "Ana García", "tipo_doc": "DNI", "num_doc": "27666999",
        "email": "agarcia@example.com", "telefono": "0342-455-1122",
        "direccion": "Bv. Pellegrini 2345, Santa Fe",
    },
    {
        "nombre": "Carlos Fernández", "tipo_doc": "DNI", "num_doc": "29555777",
        "email": "cfernandez@example.com", "telefono": "0351-422-3344",
        "direccion": "Av. Colón 678, Córdoba",
    },
    {
        "nombre": "Comercial El Progreso S.A.", "tipo_doc": "CUIT", "num_doc": "30712345678",
        "email": "ventas@elprogreso.com.ar", "telefono": "011-4345-6789",
        "direccion": "Av. Belgrano 3456, Ciudad de Buenos Aires",
    },
    {
        "nombre": "TecnoSur S.A.", "tipo_doc": "CUIT", "num_doc": "30701234567",
        "email": "info@tecnosur.com.ar", "telefono": "0221-429-8877",
        "direccion": "Calle 7 Nro 456, La Plata",
    },
]


def _build_ventas_plan() -> list[dict]:
    """Build the demo sales plan relative to today (UTC).

    Each entry: ``{cliente, metodo, items: [(sku, cantidad), ...], fecha}``.
    """
    now = datetime.now(timezone.utc)
    today = now.date()

    def at(day_offset: int, hour: int, minute: int = 0) -> datetime:
        day = today - timedelta(days=day_offset)
        return datetime.combine(day, time(hour, minute, tzinfo=timezone.utc))

    return [
        # Today — 3 sales with balanced amounts (no outlier inflates the ticket promedio)
        {"cliente": "María Fernanda López", "metodo": "transferencia",
         "items": [("MON-001", 1)], "fecha": at(0, 10, 15)},
        {"cliente": "Lucía Martínez", "metodo": "transferencia",
         "items": [("MON-002", 1)], "fecha": at(0, 11, 40)},
        {"cliente": "Juan Carlos Pérez", "metodo": "efectivo",
         "items": [("TEC-001", 2)], "fecha": at(0, 12, 5)},
        # Last 30 days
        {"cliente": "Ana García", "metodo": "transferencia",
         "items": [("MON-002", 1)], "fecha": at(1, 15, 30)},
        {"cliente": "Comercial El Progreso S.A.", "metodo": "transferencia",
         "items": [("NBK-001", 1), ("MOU-001", 1)], "fecha": at(2, 14, 30)},
        {"cliente": "Carlos Fernández", "metodo": "efectivo",
         "items": [("HUB-001", 1)], "fecha": at(4, 10, 0)},
        {"cliente": "Lucía Martínez", "metodo": "transferencia",
         "items": [("PC-001", 1), ("MOU-001", 2)], "fecha": at(7, 16, 45)},
        {"cliente": "María Fernanda López", "metodo": "efectivo",
         "items": [("RED-001", 1)], "fecha": at(11, 12, 20)},
        {"cliente": "TecnoSur S.A.", "metodo": "transferencia",
         "items": [("IMP-001", 1), ("SW-001", 1)], "fecha": at(14, 17, 10)},
        {"cliente": "Juan Carlos Pérez", "metodo": "efectivo",
         "items": [("TEC-002", 1), ("MOU-001", 1)], "fecha": at(18, 11, 50)},
        {"cliente": "Ana García", "metodo": "transferencia",
         "items": [("NBK-001", 1)], "fecha": at(23, 14, 25)},
        {"cliente": "Carlos Fernández", "metodo": "transferencia",
         "items": [("IMP-001", 1), ("MON-001", 1)], "fecha": at(28, 10, 40)},
        # Earlier in the year (outside the 30-day trend window)
        {"cliente": "Comercial El Progreso S.A.", "metodo": "transferencia",
         "items": [("MON-001", 2)], "fecha": datetime(2026, 2, 10, 12, 0, tzinfo=timezone.utc)},
        {"cliente": "TecnoSur S.A.", "metodo": "efectivo",
         "items": [("PC-001", 1)], "fecha": datetime(2026, 4, 22, 11, 30, tzinfo=timezone.utc)},
        {"cliente": "Lucía Martínez", "metodo": "transferencia",
         "items": [("MON-002", 1), ("RED-001", 1)], "fecha": datetime(2026, 6, 15, 16, 0, tzinfo=timezone.utc)},
    ]


# ── Helpers ───────────────────────────────────────────────────────────


def _build_items(productos: dict[str, Producto], skus: list[tuple[str, int]]) -> list[dict]:
    """Turn ``[(sku, cantidad), ...]`` into the item payload for VentaService."""
    items = []
    for sku, cantidad in skus:
        prod = productos[sku]
        items.append(
            {
                "producto_id": prod.id,
                "cantidad": cantidad,
                "precio_unitario": float(prod.precio),
                "iva_porcentaje": IVA_DEFAULT,
            }
        )
    return items


def _build_pagos(items: list[dict], metodo: str) -> list[dict]:
    """Compute a single payment covering the sale total (IVA included)."""
    total = sum(
        calcular_iva(i["precio_unitario"], i["iva_porcentaje"])["total"] * i["cantidad"]
        for i in items
    )
    return [{"monto": round(total, 2), "metodo_pago": metodo}]


async def _backdate_venta(session: AsyncSession, venta, fecha: datetime) -> None:
    """Backdate ``created_at`` on the sale and its payments."""
    venta.created_at = fecha
    for pago in venta.pagos:
        pago.created_at = fecha
    await session.flush()


# ── Seed steps ────────────────────────────────────────────────────────


async def _seed_categorias(session: AsyncSession) -> dict[str, Categoria]:
    categorias: dict[str, Categoria] = {}
    for cat_def in CATEGORIAS:
        result = await session.execute(
            select(Categoria).where(Categoria.nombre == cat_def["nombre"])
        )
        cat = result.scalar_one_or_none()
        if cat is None:
            cat = Categoria(nombre=cat_def["nombre"], descripcion=cat_def["descripcion"])
            session.add(cat)
            await session.flush()
        categorias[cat.nombre] = cat
    return categorias


async def _seed_productos(
    session: AsyncSession, categorias: dict[str, Categoria]
) -> dict[str, Producto]:
    productos: dict[str, Producto] = {}
    for prod_def in PRODUCTOS:
        result = await session.execute(
            select(Producto).where(Producto.codigo_sku == prod_def["sku"])
        )
        prod = result.scalar_one_or_none()
        if prod is None:
            prod = Producto(
                codigo_sku=prod_def["sku"],
                nombre=prod_def["nombre"],
                descripcion=prod_def["descripcion"],
                precio=prod_def["precio"],
                iva_porcentaje=IVA_DEFAULT,
                categoria_id=categorias[prod_def["categoria"]].id,
            )
            session.add(prod)
            await session.flush()
        productos[prod_def["sku"]] = prod
    return productos


async def _seed_inventario(
    session: AsyncSession, productos: dict[str, Producto], sucursal_id: uuid.UUID
) -> None:
    for prod_def in PRODUCTOS:
        prod = productos[prod_def["sku"]]
        result = await session.execute(
            select(Inventario).where(
                Inventario.producto_id == prod.id,
                Inventario.sucursal_id == sucursal_id,
            )
        )
        if result.scalar_one_or_none() is None:
            session.add(
                Inventario(
                    producto_id=prod.id,
                    sucursal_id=sucursal_id,
                    cantidad=prod_def["stock"],
                    stock_minimo=prod_def["stock_minimo"],
                )
            )
    await session.flush()


async def _seed_clientes(session: AsyncSession, sucursal_id: uuid.UUID) -> dict[str, Cliente]:
    clientes: dict[str, Cliente] = {}
    for cli_def in CLIENTES:
        cli = Cliente(
            nombre=cli_def["nombre"],
            tipo_doc=cli_def["tipo_doc"],
            num_doc=cli_def["num_doc"],
            email=cli_def["email"],
            telefono=cli_def["telefono"],
            direccion=cli_def["direccion"],
            sucursal_id=sucursal_id,
            activo=True,
        )
        session.add(cli)
        await session.flush()
        clientes[cli_def["nombre"]] = cli
    return clientes


async def _seed_ventas(
    session: AsyncSession,
    productos: dict[str, Producto],
    clientes: dict[str, Cliente],
    sucursal_id: uuid.UUID,
    user_id: uuid.UUID,
) -> int:
    venta_service = VentaService(session)
    plan = _build_ventas_plan()
    created = 0
    for entry in plan:
        items = _build_items(productos, entry["items"])
        pagos = _build_pagos(items, entry["metodo"])
        venta = await venta_service.create(
            cliente_id=clientes[entry["cliente"]].id,
            sucursal_id=sucursal_id,
            user_id=user_id,
            items=items,
            pagos=pagos,
        )
        await _backdate_venta(session, venta, entry["fecha"])
        created += 1
        logger.info(
            "Created demo sale for %s (%d items, total ARS %.2f)",
            entry["cliente"], len(items), float(venta.total),
        )
    return created


async def _delete_demo_data(session: AsyncSession) -> None:
    """Remove all demo-scoped rows (used by ``force=True``)."""
    await session.execute(delete(Venta))
    await session.execute(delete(Inventario))
    await session.execute(delete(Producto))
    await session.execute(delete(Cliente))
    await session.execute(delete(Categoria))


# ── Entry point ───────────────────────────────────────────────────────


async def seed_demo(force: bool = False) -> None:
    """Populate the database with demo data (idempotent).

    Skips when any Cliente already exists, unless ``force=True`` deletes
    the demo rows first and re-seeds from scratch.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    async with async_session_factory() as session:
        try:
            existing = (
                await session.execute(select(Cliente.id).limit(1))
            ).scalar_one_or_none()
            if existing and not force:
                logger.info("Demo data already present, skipping")
                return

            if force:
                await _delete_demo_data(session)
                await session.commit()
                logger.info("Removed previous demo data")

            sucursal_id = await resolve_sucursal_id(session, None)

            result = await session.execute(
                select(User.id).where(User.email == settings.ADMIN_EMAIL)
            )
            user_id = result.scalar_one_or_none()
            if user_id is None:
                raise RuntimeError(
                    f"Admin user '{settings.ADMIN_EMAIL}' not found — run the "
                    "infrastructure seed first (app.core.seed)"
                )

            categorias = await _seed_categorias(session)
            productos = await _seed_productos(session, categorias)
            await _seed_inventario(session, productos, sucursal_id)
            clientes = await _seed_clientes(session, sucursal_id)
            await session.commit()

            ventas_created = await _seed_ventas(
                session, productos, clientes, sucursal_id, user_id
            )
            await session.commit()

            logger.info(
                "Demo data seeded successfully: %d categorias, %d productos, "
                "%d clientes, %d ventas",
                len(categorias), len(productos), len(clientes), ventas_created,
            )
        except Exception:
            await session.rollback()
            raise


def main() -> None:
    """Entry point for ``python -m app.core.seed_demo``."""
    asyncio.run(seed_demo())


if __name__ == "__main__":
    main()
