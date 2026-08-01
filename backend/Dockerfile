# =============================================================================
# Multi-stage build: python:3.12-slim
# =============================================================================

# ── Stage 1: Builder ────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy only dependency files (aprovecha cache de capas)
COPY pyproject.toml ./

# Crear directorio mínimo para que setuptools encuentre el paquete
RUN mkdir -p app && touch app/__init__.py

# Instalar dependencias + paquete
RUN pip install --user --upgrade pip && \
    pip install --user --no-warn-script-location .

# ── Stage 2: Runtime ────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/root/.local/bin:$PATH"

# Runtime libs (sin herramientas de compilación)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Paquetes instalados desde builder
COPY --from=builder /root/.local /root/.local

# Código de la aplicación
COPY ./app ./app
COPY ./alembic ./alembic
COPY ./alembic.ini .
COPY ./entrypoint.sh ./entrypoint.sh
RUN sed -i 's/\r$//' ./entrypoint.sh && chmod +x ./entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
