"""Default-sucursal resolution for the single-sucursal deployment.

Create payloads (VentaCreate, ClienteCreate, AjusteRequest) accept an
optional ``sucursal_id``. When omitted, callers resolve the seeded
"Sucursal Principal" branch server-side so clients do not need to know
its (randomly generated) UUID.
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.models import Sucursal
from app.shared.exceptions import BadRequest

DEFAULT_SUCURSAL_NOMBRE = "Sucursal Principal"


async def resolve_sucursal_id(
    db: AsyncSession, sucursal_id: uuid.UUID | None
) -> uuid.UUID:
    """Return ``sucursal_id`` when provided, otherwise resolve the default branch.

    The default is the seeded "Sucursal Principal" branch. Raises 400 when no
    default branch exists (e.g. the database was not seeded).
    """
    if sucursal_id is not None:
        return sucursal_id

    result = await db.execute(
        select(Sucursal.id).where(Sucursal.nombre == DEFAULT_SUCURSAL_NOMBRE)
    )
    default_id = result.scalar_one_or_none()
    if default_id is None:
        raise BadRequest(
            detail=(
                "No sucursal_id provided and no default branch "
                f"('{DEFAULT_SUCURSAL_NOMBRE}') exists — run the database seed "
                "or pass sucursal_id explicitly"
            )
        )
    return default_id
