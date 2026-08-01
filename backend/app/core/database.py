"""Async SQLAlchemy engine, session factory, and dependency.

Also provides an Alembic-compatible async migration runner helper.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an async DB session."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# ── Alembic async migration runner ─────────────────────────────────


async def run_async_migration() -> None:
    """Placeholder for Alembic's async migration context.

    Called by Alembic's env.py when using ``alembic init -t async``.
    The actual migration logic lives in ``alembic/env.py``.
    """
    async with engine.begin() as conn:
        from alembic import command
        from alembic.config import Config

        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
