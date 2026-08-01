"""Create roles, permissions, clientes, categorias, productos tables & add sucursal_id to users.

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # ── Sucursales (branches) ───────────────────────────────────────
    op.create_table(
        "sucursales",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nombre", sa.String(150), nullable=False, unique=True),
        sa.Column("direccion", sa.String(300), nullable=True),
        sa.Column("telefono", sa.String(50), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Add sucursal_id to users ────────────────────────────────────
    op.add_column(
        "users",
        sa.Column(
            "sucursal_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("sucursales.id", ondelete="SET NULL"),
            nullable=True,
            index=True,
        ),
    )

    # ── Permissions ─────────────────────────────────────────────────
    op.create_table(
        "permissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("codename", sa.String(100), nullable=False, unique=True, index=True),
        sa.Column("nombre", sa.String(150), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("modulo", sa.String(50), nullable=False, server_default="general"),
    )

    # ── Roles ───────────────────────────────────────────────────────
    op.create_table(
        "roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nombre", sa.String(100), nullable=False, unique=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
    )

    # ── Association: users_roles ────────────────────────────────────
    op.create_table(
        "users_roles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    )

    # ── Association: roles_permissions ──────────────────────────────
    op.create_table(
        "roles_permissions",
        sa.Column("role_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )

    # ── Clientes ────────────────────────────────────────────────────
    op.create_table(
        "clientes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("email", sa.String(255), nullable=True, index=True),
        sa.Column("telefono", sa.String(50), nullable=True),
        sa.Column("direccion", sa.String(300), nullable=True),
        sa.Column("tipo_doc", sa.String(20), nullable=False, server_default="DNI"),
        sa.Column("num_doc", sa.String(50), nullable=False),
        sa.Column("sucursal_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sucursales.id"), nullable=False, index=True),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("tipo_doc", "num_doc", name="uq_cliente_tipo_doc_num_doc"),
    )

    # ── Categorias ──────────────────────────────────────────────────
    op.create_table(
        "categorias",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nombre", sa.String(150), nullable=False, unique=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Productos ───────────────────────────────────────────────────
    op.create_table(
        "productos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("codigo_sku", sa.String(50), nullable=False, unique=True, index=True),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("precio", sa.Numeric(12, 2), nullable=False),
        sa.Column("iva_porcentaje", sa.Numeric(4, 2), nullable=False, server_default=sa.text("21.00")),
        sa.Column("categoria_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("categorias.id"), nullable=True, index=True),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("productos")
    op.drop_table("categorias")
    op.drop_table("clientes")
    op.drop_table("roles_permissions")
    op.drop_table("users_roles")
    op.drop_table("roles")
    op.drop_table("permissions")
    op.drop_column("users", "sucursal_id")
    op.drop_table("sucursales")
