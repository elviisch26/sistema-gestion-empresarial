"""Shared base: declarative Base, generic BaseRepository, and UnitOfWork."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

# ═══════════════════════════════════════════════════════════════════
# Declarative Base
# ═══════════════════════════════════════════════════════════════════


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""

    # Default repr for quick debugging
    def __repr__(self) -> str:
        cols = []
        for c in self.__table__.columns:
            val = getattr(self, c.name, None)
            cols.append(f"{c.name}={val!r}")
        return f"{self.__class__.__name__}({', '.join(cols)})"


# ═══════════════════════════════════════════════════════════════════
# UUID PK mixin
# ═══════════════════════════════════════════════════════════════════


class UUIDMixin:
    """Mixin that provides a UUID primary key."""

    id: Any  # populated by declarative base


# ═══════════════════════════════════════════════════════════════════
# Generic Repository
# ═══════════════════════════════════════════════════════════════════

ModelT = TypeVar("ModelT", bound="Base")


class BaseRepository(Generic[ModelT]):
    """Generic async repository with common CRUD operations.

    Usage::

        class UserRepository(BaseRepository[User]):
            pass
    """

    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        self.session = session
        self.model = model

    async def get(self, id: uuid.UUID) -> ModelT | None:
        """Fetch a single record by primary key."""
        return await self.session.get(self.model, id)

    async def list(
        self,
        skip: int = 0,
        limit: int = 100,
        order_by: Any | None = None,
    ) -> Sequence[ModelT]:
        """Fetch a paginated list of records."""
        stmt = select(self.model)
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def save(self, entity: ModelT) -> ModelT:
        """Add a new entity to the session (caller must commit/flush)."""
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def delete(self, entity: ModelT) -> None:
        """Mark an entity for deletion (caller must commit/flush)."""
        await self.session.delete(entity)
        await self.session.flush()

    async def count(self) -> int:
        """Return the total number of records."""
        stmt = select(self.model)
        result = await self.session.execute(stmt)
        return len(result.scalars().all())


# ═══════════════════════════════════════════════════════════════════
# Unit of Work
# ═══════════════════════════════════════════════════════════════════


class UnitOfWork:
    """Context manager that commits on success or rolls back on error.

    Usage::

        async with UnitOfWork(session):
            repo1.save(entity_a)
            repo2.save(entity_b)
            # auto-commits if no exception
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def __aenter__(self) -> UnitOfWork:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        if exc_type is not None:
            await self.session.rollback()
        else:
            await self.session.commit()
