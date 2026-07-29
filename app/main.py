"""FastAPI application factory, lifespan, and route mounting."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.shared.exceptions import AppException

# ── Lifespan ────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan: startup / shutdown tasks."""
    # Startup: nothing yet (Redis connection will be added later)
    yield
    # Shutdown: cleanup (engine disposal will be added later)


# ── App factory ─────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
)

# ── CORS ────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)


# ── Global exception handler ────────────────────────────────────────


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle custom ``AppException`` subclasses."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": exc.error_code,
        },
    )


# ── Router mounts ───────────────────────────────────────────────────


def register_routers(app: FastAPI) -> None:
    """Import and register all module routers.

    Each router is mounted under ``{settings.API_V1_PREFIX}/{module}``.
    """
    from app.auth.router import router as auth_router
    from app.users.router import router as users_router
    from app.roles.router import router as roles_router
    from app.clientes.router import router as clientes_router
    from app.productos.router import router as productos_router
    from app.inventario.router import router as inventario_router
    from app.ventas.router import router as ventas_router
    from app.dashboard.router import router as dashboard_router
    from app.reportes.router import router as reportes_router

    app.include_router(auth_router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Auth"])
    app.include_router(users_router, prefix=f"{settings.API_V1_PREFIX}/usuarios", tags=["Usuarios"])
    app.include_router(roles_router, prefix=f"{settings.API_V1_PREFIX}/roles", tags=["Roles"])
    app.include_router(clientes_router, prefix=f"{settings.API_V1_PREFIX}/clientes", tags=["Clientes"])
    app.include_router(productos_router, prefix=f"{settings.API_V1_PREFIX}/productos", tags=["Productos"])
    app.include_router(inventario_router, prefix=f"{settings.API_V1_PREFIX}/inventario", tags=["Inventario"])
    app.include_router(ventas_router, prefix=f"{settings.API_V1_PREFIX}/ventas", tags=["Ventas"])
    app.include_router(dashboard_router, prefix=f"{settings.API_V1_PREFIX}/dashboard", tags=["Dashboard"])
    app.include_router(reportes_router, prefix=f"{settings.API_V1_PREFIX}/reportes", tags=["Reportes"])


register_routers(app)


# ── Health check ────────────────────────────────────────────────────


@app.get(f"{settings.API_V1_PREFIX}/health")
async def health_check() -> dict:
    """Simple liveness probe."""
    return {"status": "ok", "version": "0.1.0"}
