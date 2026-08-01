# Sistema de Gestión Empresarial

Sistema de gestión empresarial multisucursal con 8 módulos integrados. API REST construida con FastAPI, SQLAlchemy asíncrono, PostgreSQL y Docker + **frontend SPA** con React.

## Stack

| Tecnología | Versión |
|---|---|
| Python | 3.12+ |
| FastAPI | 0.115+ |
| SQLAlchemy | 2.0+ (asíncrono) |
| Base de datos | PostgreSQL 16 |
| Driver | asyncpg |
| Cache | Redis 7 |
| Autenticación | JWT (access + refresh) |
| Contenedores | Docker + docker-compose |
| Migraciones | Alembic asíncrono |
| Frontend | React 18 + Vite + TypeScript |
| UI | Tailwind CSS 4 + TanStack Query + React Router |

## Estructura del proyecto

```
.
├── backend/                 # API FastAPI
│   ├── app/                 # Código de la aplicación
│   ├── tests/               # Tests (pytest + SQLite en memoria)
│   ├── alembic/             # Migraciones
│   ├── pyproject.toml       # Dependencias y configuración Python
│   └── Dockerfile
├── frontend/                # SPA React
│   ├── src/                 # Código de la aplicación
│   ├── e2e/                 # Tests Playwright (CI)
│   └── package.json
├── .github/workflows/ci.yml # CI/CD
└── docker-compose.yml       # Orquestación (app + postgres + redis)
```

## Módulos

| Módulo | Endpoints | Descripción |
|---|---|---|
| 🔐 **Auth** | 4 | Login JWT, refresh token, cambio de contraseña, perfil `/me` |
| 👥 **Usuarios** | 5 | CRUD de usuarios, activar/desactivar |
| 🛡️ **Roles** | 6 | CRUD de roles, matriz de permisos RBAC |
| 👤 **Clientes** | 5 | CRUD de clientes, documento único por sucursal |
| 📦 **Productos** | 6 | CRUD de productos y categorías, desglose de IVA |
| 📊 **Inventario** | 4 | Stock por sucursal, movimientos, alerta de stock bajo |
| 💰 **Ventas** | 5 | Venta atómica (UnitOfWork), anulación, recibo PDF |
| 📈 **Dashboard** | 3 | KPIs cacheados en Redis, tendencias, top productos |
| 📑 **Reportes** | 3 | Exportación CSV/XLSX de ventas, inventario, clientes |

**Total**: 44 endpoints RESTful bajo `/api/v1/`.

## Arquitectura

### Backend

```
backend/app/
├── main.py                 # Punto de entrada FastAPI
├── core/                   # Configuración, DB, seguridad, dependencias
│   ├── config.py           # Settings con Pydantic
│   ├── database.py         # Engine asíncrono + session factory
│   ├── security.py         # JWT + bcrypt
│   ├── dependencies.py     # get_current_user, require_permission
│   ├── models.py           # Modelo transversal (Sucursal)
│   └── seed.py             # Datos iniciales idempotentes
├── shared/                 # Base compartida
│   ├── base.py             # BaseRepository[T] + UnitOfWork
│   ├── schemas.py          # PaginatedResponse, ErrorResponse
│   └── exceptions.py       # Jerarquía de excepciones
├── auth/                   # Autenticación
├── users/                  # Usuarios
├── roles/                  # Roles y permisos
├── clientes/               # Clientes
├── productos/              # Productos y categorías
├── inventario/             # Stock y movimientos
├── ventas/                 # Ventas, recibos PDF
├── dashboard/              # KPIs y tendencias
└── reportes/               # Exportación CSV/XLSX
```

### Frontend

```
frontend/src/
├── api/                    # Clientes HTTP por módulo (Axios)
├── components/
│   ├── layout/             # ShellLayout, Sidebar, Header, Breadcrumb
│   ├── ui/                 # Button, Input, Table, Modal, Badge, ...
│   └── dashboard/          # KPICard, TrendChart, TopProductsTable
├── contexts/               # AuthContext (login, tokens, permisos)
├── hooks/                  # TanStack Query + useVentaForm, usePagination
├── lib/                    # Axios interceptor, tokenStorage, format
├── mocks/                  # MSW (tests de integración)
├── pages/                  # Una página por ruta (por módulo)
├── types/                  # Tipos 1:1 con los schemas del backend
└── router.tsx              # Rutas lazy + AuthGuard
```

### Patrones

- **3 capas**: Router → Service → Repository
- **Repositorio genérico**: `BaseRepository[T]` con operaciones CRUD comunes
- **UnitOfWork**: Transacciones atómicas (crítico para ventas → inventario)
- **RBAC**: Matriz muchos-a-muchos (usuarios ↔ roles ↔ permisos)
- **Cache**: Redis con TTL de 5 minutos para KPIs del dashboard

## Base de datos

13 tablas con claves UUID, migraciones con Alembic asíncrono.

```mermaid
erDiagram
    Sucursal ||--o{ User : tiene
    Sucursal ||--o{ Cliente : tiene
    Sucursal ||--o{ Inventario : tiene
    Sucursal ||--o{ Venta : registra
    User }o--o{ Role : "usuarios_roles"
    Role }o--o{ Permission : "roles_permissions"
    Categoria ||--o{ Producto : clasifica
    Producto ||--o{ Inventario : "stock por sucursal"
    Producto ||--o{ DetalleVenta : incluye
    Cliente ||--o{ Venta : realiza
    Venta ||--o{ DetalleVenta : contiene
    Venta ||--o{ VentaPago : registra
    Producto ||--o{ MovimientoInventario : audita
```

## Requisitos

- Docker y docker-compose
- O Python 3.12+ y PostgreSQL 16 local
- Node.js 20+ (solo para frontend)

## Inicio rápido (backend)

```bash
# Clonar el repositorio
git clone https://github.com/elviisch26/sistema-gestion-empresarial.git
cd sistema-gestion-empresarial

# Copiar configuración
cp .env.example .env

# Iniciar servicios (migraciones y seed se ejecutan automáticamente)
docker compose up -d
```

El entrypoint del contenedor `app` espera a que la base de datos esté lista, aplica las migraciones de Alembic y siembra los datos iniciales (idempotente) antes de arrancar el servidor. No hace falta correr `alembic upgrade head` ni el seed manualmente.

> Para re-sembrar manualmente: `docker compose exec app python -c "import asyncio; from app.core.seed import seed_database; asyncio.run(seed_database())"`

El servidor arranca en `http://localhost:8000`.

La documentación interactiva está disponible en:
- Swagger: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`

### Usuario admin por defecto

| Campo | Valor |
|---|---|
| Email | `admin@example.com` |
| Contraseña | `admin123` |

> **Importante**: Cambiar estas credenciales en producción mediante las variables de entorno `ADMIN_EMAIL` y `ADMIN_PASSWORD`.

## Frontend (SPA)

```bash
# Desde la raíz del repo
cd frontend
npm install
npm run dev
```

El frontend arranca en `http://localhost:5173`. Vite redirige `/api` hacia `http://localhost:8000` (necesitás el backend corriendo).

- Login: `admin@example.com` / `admin123`
- Tests: `npm test` (Vitest + MSW)
- Build: `npm run build`

## Desarrollo sin Docker

```bash
# Backend — trabajar desde backend/
cd backend

# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -e ".[dev]"

# Configurar variables de entorno (docker-compose usa la del root)
cp ../.env .env

# Ejecutar migraciones
alembic upgrade head

# Sembrar datos
python -c "import asyncio; from app.core.seed import seed_database; asyncio.run(seed_database())"

# Iniciar servidor
uvicorn app.main:app --reload
```

## Tests (backend)

Los tests usan SQLite en memoria (aiosqlite), no requieren PostgreSQL ni Redis.

```bash
cd backend
pip install -e ".[dev]"
pytest tests/ -v --tb=short
```

Actualmente **71 tests** pasan correctamente (1 skipped) cubriendo:

| Archivo | Tests | Cobertura |
|---|---|---|
| `test_auth.py` | 11 | Login, refresh, cambio de contraseña, `/me`, 401 |
| `test_usuarios.py` | 9 | CRUD, permisos, activar/desactivar |
| `test_roles.py` | 8 | CRUD, matriz de permisos, sincronización |
| `test_clientes.py` | 9 | CRUD, documento único, paginación |
| `test_productos.py` | 7 | CRUD, IVA, SKU único, categorías |
| `test_inventario.py` | 8 | Stock, ajustes, movimientos, stock bajo |
| `test_ventas.py` | 8 | Venta atómica, anulación, stock, permisos |
| `test_dashboard.py` | 5 | KPIs, tendencias, top productos |
| `test_reportes.py` | 7 | CSV, XLSX, content-type |
| **Total** | **72** | |

## Variables de entorno

Principales variables en `.env`:

| Variable | Default | Descripción |
|---|---|---|
| `DB_HOST` | `localhost` | Host de PostgreSQL |
| `DB_PORT` | `5432` | Puerto de PostgreSQL |
| `DB_USER` | `postgres` | Usuario de BD |
| `DB_PASSWORD` | `postgres` | Contraseña de BD |
| `DB_NAME` | `sge` | Nombre de la BD |
| `SECRET_KEY` | `change-me...` | Clave secreta para JWT |
| `REDIS_HOST` | `localhost` | Host de Redis |
| `CORS_ORIGINS` | `http://localhost:5173` | Orígenes permitidos |

## Licencia

MIT
