#!/bin/sh
# =============================================================================
# Container entrypoint: wait for DB → apply migrations → seed → start app.
# Idempotent: safe on every start/restart.
# =============================================================================
set -e

echo "[entrypoint] Waiting for database to be ready..."

python - <<'PY'
import asyncio
import sys

from sqlalchemy import text

from app.core.database import engine


async def wait_for_db(max_attempts: int = 30, delay: float = 2.0) -> None:
    for attempt in range(1, max_attempts + 1):
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            print("[entrypoint] Database is ready.")
            return
        except Exception as exc:  # pragma: no cover - connection retry
            print(
                f"[entrypoint] Database not ready (attempt {attempt}/{max_attempts}): {exc}",
                file=sys.stderr,
            )
            await asyncio.sleep(delay)
    print("[entrypoint] Database did not become ready in time.", file=sys.stderr)
    sys.exit(1)


asyncio.run(wait_for_db())
PY

echo "[entrypoint] Applying migrations..."
alembic upgrade head

echo "[entrypoint] Seeding database (idempotent)..."
python - <<'PY'
import asyncio
import logging

# Silence SQLAlchemy engine echo (DEBUG) and seed INFO chatter during startup.
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

from app.core.seed import seed_database

asyncio.run(seed_database())
print("[entrypoint] Seed complete.")
PY

echo "[entrypoint] Starting application..."
exec "$@"
