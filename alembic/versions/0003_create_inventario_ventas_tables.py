"""Create inventario (stock), movimientos_inventario, ventas, detalles_venta, ventas_pagos tables.

Revision ID: 0003
Revises: 0002
Create Date: 2026-07-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # ── Inventario (stock per product per branch) ─────────────────────
    op.create_table(
        "inventario",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("producto_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("productos.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("sucursal_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sucursales.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("cantidad", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("stock_minimo", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("producto_id", "sucursal_id", name="uq_inventario_producto_sucursal"),
    )

    # ── Movimientos Inventario (audit trail) ──────────────────────────
    op.create_table(
        "movimientos_inventario",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("producto_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("productos.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("sucursal_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sucursales.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("tipo", sa.String(20), nullable=False, server_default="ajuste"),
        sa.Column("cantidad", sa.Integer(), nullable=False),
        sa.Column("stock_resultante", sa.Integer(), nullable=True),
        sa.Column("referencia_id", sa.String(100), nullable=True),
        sa.Column("referencia_tipo", sa.String(50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Ventas (sales header) ─────────────────────────────────────────
    op.create_table(
        "ventas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("cliente_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("sucursal_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sucursales.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("total", sa.Numeric(14, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("iva_total", sa.Numeric(12, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("estado", sa.String(20), nullable=False, server_default="completada"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # ── Detalles Venta (line items) ───────────────────────────────────
    op.create_table(
        "detalles_venta",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("venta_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("ventas.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("producto_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("cantidad", sa.Integer(), nullable=False),
        sa.Column("precio_unitario", sa.Numeric(12, 2), nullable=False),
        sa.Column("iva_porcentaje", sa.Numeric(4, 2), nullable=False),
        sa.Column("subtotal", sa.Numeric(14, 2), nullable=False),
    )

    # ── Ventas Pagos (payments) ───────────────────────────────────────
    op.create_table(
        "ventas_pagos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("venta_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("ventas.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("monto", sa.Numeric(12, 2), nullable=False),
        sa.Column("metodo_pago", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ventas_pagos")
    op.drop_table("detalles_venta")
    op.drop_table("ventas")
    op.drop_table("movimientos_inventario")
    op.drop_table("inventario")
