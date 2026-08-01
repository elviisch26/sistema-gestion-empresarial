"""Test configuration, fixtures, and database lifecycle.

Uses SQLite (aiosqlite) for fast, isolated tests with no external DB.
PostgreSQL-specific types (UUID) are patched via SQLAlchemy @compiles.
"""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.types import Uuid

# ── Patch PostgreSQL UUID for SQLite ────────────────────────────────
# Must happen before any model imports that reference UUID columns.

# Fix 1: DDL compilation — store UUID as VARCHAR(36) in SQLite
@compiles(PG_UUID, "sqlite")
def _compile_uuid_sqlite(type_, compiler, **kw):
    return "VARCHAR(36)"

# Fix 2: Runtime bind processor — SQLAlchemy's Uuid.bind_processor
# uses `.hex` (32 chars, no hyphens). The RBAC query in require_permission
# passes a string with hyphens (str(uuid.UUID)). These won't match.
# Override to use `str()` (with hyphens) so comparisons work.
_original_uuid_bp = Uuid.bind_processor


def _patched_uuid_bp(self, dialect):
    if dialect.name == "sqlite" and self.as_uuid:
        def process(value):
            if value is not None:
                return str(value)
            return value
        return process
    return _original_uuid_bp(self, dialect)


Uuid.bind_processor = _patched_uuid_bp


# Now safe to import app modules
# Import ALL models so Base.metadata includes every table for create_all
import app.core.models  # noqa: E402, F401 — Sucursal
import app.auth.models  # noqa: E402, F401 — User
import app.roles.models  # noqa: E402, F401 — Role, Permission, assoc tables
import app.clientes.models  # noqa: E402, F401 — Cliente
import app.productos.models  # noqa: E402, F401 — Categoria, Producto
import app.inventario.models  # noqa: E402, F401 — Inventario, MovimientoInventario
import app.ventas.models  # noqa: E402, F401 — Venta, DetalleVenta, VentaPago

from app.core.database import get_db  # noqa: E402
from app.core.security import create_access_token, hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.shared.base import Base  # noqa: E402

# ═══════════════════════════════════════════════════════════════════
# Test engine
# ═══════════════════════════════════════════════════════════════════

TEST_DATABASE_URL = "sqlite+aiosqlite://"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# Enable foreign keys in SQLite at connection level
@event.listens_for(test_engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# ═══════════════════════════════════════════════════════════════════
# Database lifecycle
# ═══════════════════════════════════════════════════════════════════


@pytest.fixture(scope="session")
def event_loop():
    """Session-scoped event loop for all async fixtures."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def _setup_db():
    """Create all tables before each test, drop after.

    This ensures complete isolation between tests.
    """
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# ═══════════════════════════════════════════════════════════════════
# Override FastAPI dependencies
# ═══════════════════════════════════════════════════════════════════


async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a test session instead of the production one."""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = _override_get_db


# ═══════════════════════════════════════════════════════════════════
# Test data fixtures
# ═══════════════════════════════════════════════════════════════════


@pytest_asyncio.fixture
async def db_session() -> AsyncSession:
    """Provide a raw test DB session for direct queries in tests."""
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def test_branch_id(db_session: AsyncSession) -> str:
    """Create and return a default sucursal ID."""
    from app.core.models import Sucursal

    sid = uuid.uuid4()
    suc = Sucursal(
        id=sid,
        nombre="Sucursal Test",
        direccion="Test Address 123",
        telefono="000000000",
    )
    db_session.add(suc)
    await db_session.commit()
    return str(sid)


@pytest_asyncio.fixture
async def test_default_branch_id(db_session: AsyncSession) -> str:
    """Create and return the seeded 'Sucursal Principal' branch ID.

    Mirrors backend/app/core/seed.py so default-sucursal resolution
    (omitting ``sucursal_id``) can be exercised in tests.
    """
    from app.core.models import Sucursal

    sid = uuid.uuid4()
    suc = Sucursal(
        id=sid,
        nombre="Sucursal Principal",
        direccion="Av. Principal 123",
        telefono="123456789",
    )
    db_session.add(suc)
    await db_session.commit()
    return str(sid)


@pytest_asyncio.fixture
async def admin_role_id(db_session: AsyncSession) -> str:
    """Create Admin role with all permissions, return its ID."""
    from app.roles.models import Permission, Role, roles_permissions

    # Create permissions
    codenames = [
        "usuarios.list", "usuarios.create", "usuarios.read", "usuarios.update", "usuarios.delete",
        "roles.list", "roles.create", "roles.read", "roles.update", "roles.delete",
        "clientes.list", "clientes.create", "clientes.read", "clientes.update", "clientes.delete",
        "productos.list", "productos.create", "productos.read", "productos.update", "productos.delete",
        "inventario.list", "inventario.ajustar", "inventario.movimientos",
        "ventas.list", "ventas.create", "ventas.read", "ventas.anular",
        "dashboard.view", "reportes.view",
    ]
    perm_map: dict[str, Permission] = {}
    for cn in codenames:
        p = Permission(id=uuid.uuid4(), codename=cn, nombre=cn, modulo=cn.split(".")[0])
        db_session.add(p)
        perm_map[cn] = p
    await db_session.flush()

    role = Role(id=uuid.uuid4(), nombre="Admin", descripcion="Test admin role")
    db_session.add(role)
    await db_session.flush()

    for p in perm_map.values():
        await db_session.execute(
            roles_permissions.insert().values(role_id=role.id, permission_id=p.id)
        )
    await db_session.commit()
    return str(role.id)


@pytest_asyncio.fixture
async def test_user_id(
    db_session: AsyncSession,
    admin_role_id: str,
    test_branch_id: str,
) -> str:
    """Create an admin test user and return its ID."""
    from app.auth.models import User
    from app.roles.models import users_roles

    uid = uuid.uuid4()
    user = User(
        id=uid,
        email="test@sge-test.example",
        username="testadmin",
        hashed_password=hash_password("test1234"),
        nombre="Test",
        apellido="Admin",
        sucursal_id=uuid.UUID(test_branch_id),
        activo=True,
    )
    db_session.add(user)
    await db_session.flush()

    await db_session.execute(
        users_roles.insert().values(user_id=uid, role_id=uuid.UUID(admin_role_id))
    )
    await db_session.commit()
    return str(uid)


@pytest_asyncio.fixture
async def auth_headers(test_user_id: str) -> dict[str, str]:
    """Return authorization headers for the admin test user."""
    token = create_access_token(subject=test_user_id)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def test_cliente_id(
    db_session: AsyncSession, test_branch_id: str
) -> str:
    """Create and return a test client ID."""
    from app.clientes.models import Cliente

    cid = uuid.uuid4()
    cl = Cliente(
        id=cid,
        nombre="Cliente Test",
        email="cliente@test.local",
        telefono="111111111",
        tipo_doc="DNI",
        num_doc="12345678",
        sucursal_id=uuid.UUID(test_branch_id),
        activo=True,
    )
    db_session.add(cl)
    await db_session.commit()
    return str(cid)


@pytest_asyncio.fixture
async def test_categoria_id(db_session: AsyncSession) -> str:
    """Create and return a test category ID."""
    from app.productos.models import Categoria

    cat_id = uuid.uuid4()
    cat = Categoria(
        id=cat_id,
        nombre="Categoria Test",
        descripcion="Test category",
    )
    db_session.add(cat)
    await db_session.commit()
    return str(cat_id)


@pytest_asyncio.fixture
async def test_producto_id(
    db_session: AsyncSession, test_categoria_id: str
) -> str:
    """Create and return a test product ID."""
    from app.productos.models import Producto

    pid = uuid.uuid4()
    prod = Producto(
        id=pid,
        codigo_sku="TEST-SKU-001",
        nombre="Producto Test",
        descripcion="Test product",
        precio=100.00,
        iva_porcentaje=21.00,
        categoria_id=uuid.UUID(test_categoria_id),
        activo=True,
    )
    db_session.add(prod)
    await db_session.commit()
    return str(pid)


@pytest_asyncio.fixture
async def test_stock_data(
    db_session: AsyncSession,
    test_producto_id: str,
    test_branch_id: str,
) -> dict[str, Any]:
    """Create stock for the test product and return IDs dict."""
    from app.inventario.models import Inventario

    inv = Inventario(
        id=uuid.uuid4(),
        producto_id=uuid.UUID(test_producto_id),
        sucursal_id=uuid.UUID(test_branch_id),
        cantidad=50,
        stock_minimo=10,
    )
    db_session.add(inv)
    await db_session.commit()
    return {
        "producto_id": test_producto_id,
        "sucursal_id": test_branch_id,
    }


@pytest_asyncio.fixture
async def test_default_stock_data(
    db_session: AsyncSession,
    test_producto_id: str,
    test_default_branch_id: str,
) -> dict[str, Any]:
    """Create stock for the test product in the default branch."""
    from app.inventario.models import Inventario

    inv = Inventario(
        id=uuid.uuid4(),
        producto_id=uuid.UUID(test_producto_id),
        sucursal_id=uuid.UUID(test_default_branch_id),
        cantidad=50,
        stock_minimo=10,
    )
    db_session.add(inv)
    await db_session.commit()
    return {
        "producto_id": test_producto_id,
        "sucursal_id": test_default_branch_id,
    }


@pytest_asyncio.fixture
async def test_permission_ids(db_session: AsyncSession, admin_role_id: str) -> dict[str, str]:
    """Return dict of permission codename → ID for use in tests."""
    from app.roles.models import Permission
    from sqlalchemy import select

    result = await db_session.execute(select(Permission))
    perms = result.scalars().all()
    return {p.codename: str(p.id) for p in perms}


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Return an async HTTP client against the FastAPI test app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
