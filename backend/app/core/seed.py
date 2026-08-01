"""Database seeding: roles, permissions, admin user, and default branch.

Run with::

    python -c "from app.core.seed import seed_database; import asyncio; asyncio.run(seed_database())"

Or via a CLI command.
"""

from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User
from app.core.config import settings
from app.core.database import async_session_factory
from app.core.models import Sucursal
from app.core.security import hash_password
from app.roles.models import Permission, Role, roles_permissions, users_roles

logger = logging.getLogger(__name__)

# ── Permission definitions ──────────────────────────────────────────

MODULE_PERMISSIONS: dict[str, list[dict]] = {
    "usuarios": [
        {"codename": "usuarios.list", "nombre": "Listar usuarios"},
        {"codename": "usuarios.create", "nombre": "Crear usuarios"},
        {"codename": "usuarios.read", "nombre": "Ver usuarios"},
        {"codename": "usuarios.update", "nombre": "Actualizar usuarios"},
        {"codename": "usuarios.delete", "nombre": "Eliminar usuarios"},
    ],
    "roles": [
        {"codename": "roles.list", "nombre": "Listar roles"},
        {"codename": "roles.create", "nombre": "Crear roles"},
        {"codename": "roles.read", "nombre": "Ver roles"},
        {"codename": "roles.update", "nombre": "Actualizar roles"},
        {"codename": "roles.delete", "nombre": "Eliminar roles"},
    ],
    "clientes": [
        {"codename": "clientes.list", "nombre": "Listar clientes"},
        {"codename": "clientes.create", "nombre": "Crear clientes"},
        {"codename": "clientes.read", "nombre": "Ver clientes"},
        {"codename": "clientes.update", "nombre": "Actualizar clientes"},
        {"codename": "clientes.delete", "nombre": "Eliminar clientes"},
    ],
    "productos": [
        {"codename": "productos.list", "nombre": "Listar productos"},
        {"codename": "productos.create", "nombre": "Crear productos"},
        {"codename": "productos.read", "nombre": "Ver productos"},
        {"codename": "productos.update", "nombre": "Actualizar productos"},
        {"codename": "productos.delete", "nombre": "Eliminar productos"},
    ],
    "inventario": [
        {"codename": "inventario.list", "nombre": "Ver stock"},
        {"codename": "inventario.ajustar", "nombre": "Ajustar stock"},
        {"codename": "inventario.movimientos", "nombre": "Ver movimientos"},
    ],
    "ventas": [
        {"codename": "ventas.list", "nombre": "Listar ventas"},
        {"codename": "ventas.create", "nombre": "Crear ventas"},
        {"codename": "ventas.read", "nombre": "Ver ventas"},
        {"codename": "ventas.anular", "nombre": "Anular ventas"},
    ],
    "dashboard": [
        {"codename": "dashboard.view", "nombre": "Ver dashboard"},
    ],
    "reportes": [
        {"codename": "reportes.view", "nombre": "Ver reportes"},
    ],
}


# ── Role definitions ────────────────────────────────────────────────

ROLE_DEFINITIONS: list[dict] = [
    {
        "nombre": "Admin",
        "descripcion": "Acceso completo a todos los módulos",
        "permisos": [
            p["codename"] for module in MODULE_PERMISSIONS.values() for p in module
        ],
    },
    {
        "nombre": "Manager",
        "descripcion": "Acceso a gestión sin configuraciones sensibles",
        "permisos": [
            "usuarios.list",
            "usuarios.read",
            "roles.list",
            "roles.read",
            "clientes.list",
            "clientes.create",
            "clientes.read",
            "clientes.update",
            "productos.list",
            "productos.create",
            "productos.read",
            "productos.update",
            "inventario.list",
            "inventario.ajustar",
            "inventario.movimientos",
            "ventas.list",
            "ventas.create",
            "ventas.read",
            "ventas.anular",
            "dashboard.view",
            "reportes.view",
        ],
    },
    {
        "nombre": "Viewer",
        "descripcion": "Acceso de solo lectura",
        "permisos": [
            "usuarios.list",
            "usuarios.read",
            "roles.list",
            "roles.read",
            "clientes.list",
            "clientes.read",
            "productos.list",
            "productos.read",
            "inventario.list",
            "ventas.list",
            "ventas.read",
            "dashboard.view",
            "reportes.view",
        ],
    },
]


async def seed_database() -> None:
    """Seed the database with default data.

    Idempotent — safe to run multiple times.
    """
    async with async_session_factory() as session:
        try:
            await _seed_sucursales(session)
            await _seed_permissions(session)
            await _seed_roles(session)
            await _seed_admin_user(session)
            await session.commit()
            logger.info("Database seeded successfully")
        except Exception:
            await session.rollback()
            raise


async def _seed_sucursales(session: AsyncSession) -> None:
    """Create default branch if it doesn't exist."""
    stmt = select(Sucursal).where(Sucursal.nombre == "Sucursal Principal")
    result = await session.execute(stmt)
    if result.scalar_one_or_none():
        return

    sucursal = Sucursal(
        nombre="Sucursal Principal",
        direccion="Av. Principal 123",
        telefono="123456789",
    )
    session.add(sucursal)
    await session.flush()
    # Store in config to use later
    settings._default_sucursal_id = sucursal.id
    logger.info("Created default branch: Sucursal Principal")


async def _seed_permissions(session: AsyncSession) -> None:
    """Create all module permissions (idempotent)."""
    for module, perms in MODULE_PERMISSIONS.items():
        for p_def in perms:
            stmt = select(Permission).where(
                Permission.codename == p_def["codename"]
            )
            result = await session.execute(stmt)
            if result.scalar_one_or_none():
                continue
            perm = Permission(
                codename=p_def["codename"],
                nombre=p_def["nombre"],
                modulo=module,
            )
            session.add(perm)
    await session.flush()
    logger.info("Permissions seeded")


async def _seed_roles(session: AsyncSession) -> None:
    """Create roles and assign permissions (idempotent)."""
    # Get all permissions for lookup
    stmt = select(Permission)
    result = await session.execute(stmt)
    all_perms = {p.codename: p for p in result.scalars().all()}

    for role_def in ROLE_DEFINITIONS:
        # Check if role exists
        stmt = select(Role).where(Role.nombre == role_def["nombre"])
        result = await session.execute(stmt)
        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                nombre=role_def["nombre"],
                descripcion=role_def["descripcion"],
            )
            session.add(role)
            await session.flush()

        # Assign permissions
        for codename in role_def["permisos"]:
            perm = all_perms.get(codename)
            if perm is None:
                continue
            # Check if already assigned
            check = await session.execute(
                select(roles_permissions).where(
                    roles_permissions.c.role_id == role.id,
                    roles_permissions.c.permission_id == perm.id,
                )
            )
            if check.first() is None:
                await session.execute(
                    roles_permissions.insert().values(
                        role_id=role.id, permission_id=perm.id
                    )
                )

        logger.info("Role '%s' ready", role_def["nombre"])


async def _seed_admin_user(session: AsyncSession) -> None:
    """Create admin user with Admin role (idempotent)."""
    stmt = select(User).where(User.email == settings.ADMIN_EMAIL)
    result = await session.execute(stmt)
    if result.scalar_one_or_none():
        logger.info("Admin user already exists, skipping")
        return

    # Get Admin role
    stmt = select(Role).where(Role.nombre == "Admin")
    result = await session.execute(stmt)
    admin_role = result.scalar_one_or_none()
    if admin_role is None:
        logger.warning("Admin role not found, creating user without role")
        admin_role = None

    # Get default sucursal
    default_sucursal_id = getattr(settings, "_default_sucursal_id", None)
    if default_sucursal_id is None:
        stmt = select(Sucursal).where(Sucursal.nombre == "Sucursal Principal")
        result = await session.execute(stmt)
        suc = result.scalar_one_or_none()
        default_sucursal_id = suc.id if suc else None

    user = User(
        email=settings.ADMIN_EMAIL,
        username="admin",
        hashed_password=hash_password(settings.ADMIN_PASSWORD),
        nombre="Admin",
        apellido="Sistema",
        sucursal_id=default_sucursal_id,
    )
    session.add(user)
    await session.flush()

    if admin_role:
        await session.execute(
            users_roles.insert().values(user_id=user.id, role_id=admin_role.id)
        )

    logger.info("Admin user created: %s", settings.ADMIN_EMAIL)


def main() -> None:
    """Entry point for ``python -m app.core.seed``."""
    asyncio.run(seed_database())


if __name__ == "__main__":
    main()
