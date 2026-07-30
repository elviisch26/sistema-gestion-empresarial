# Sistema de Gestión Empresarial

Sistema de gestión empresarial multisu cursal con 8 módulos integrados. API REST construida con FastAPI, SQLAlchemy asíncrono, PostgreSQL y Docker.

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

## Módulos

| Módulo | Endpoints | Descripción |
|---|---|---|
| 🔐 **Auth** | 3 | Login JWT, refresh token, cambio de contraseña |
| 👥 **Usuarios** | 5 | CRUD de usuarios, activar/desactivar |
| 🛡️ **Roles** | 6 | CRUD de roles, matriz de permisos RBAC |
| 👤 **Clientes** | 5 | CRUD de clientes, documento único por sucursal |
| 📦 **Productos** | 6 | CRUD de productos y categorías, desglose de IVA |
| 📊 **Inventario** | 4 | Stock por sucursal, movimientos, alerta de stock bajo |
| 💰 **Ventas** | 5 | Venta atómica (UnitOfWork), anulación, recibo PDF |
| 📈 **Dashboard** | 3 | KPIs cacheados en Redis, tendencias, top productos |
| 📑 **Reportes** | 3 | Exportación CSV/XLSX de ventas, inventario, clientes |

**Total**: 43 endpoints RESTful bajo `/api/v1/`.

## Arquitectura

```
app/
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

## Inicio rápido

```bash
# Clonar el repositorio
git clone https://github.com/elviisch26/sistema-gestion-empresarial.git
cd sistema-gestion-empresarial

# Copiar configuración
cp .env.example .env

# Iniciar servicios
docker compose up -d

# Ejecutar migraciones
docker compose exec app alembic upgrade head

# Sembrar datos iniciales
docker compose exec app python -c "
import asyncio
from app.core.seed import seed_database
asyncio.run(seed_database())
"
```

El servidor arranca en `http://localhost:8000`.

La documentación interactiva está disponible en:
- Swagger: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`

### Usuario admin por defecto

| Campo | Valor |
|---|---|
| Email | `admin@sge.local` |
| Contraseña | `admin123` |

> **Importante**: Cambiar estas credenciales en producción mediante las variables de entorno `ADMIN_EMAIL` y `ADMIN_PASSWORD`.

## Desarrollo sin Docker

```bash
# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Instalar dependencias
pip install -e ".[dev]"

# Configurar variables de entorno
cp .env.example .env

# Ejecutar migraciones
alembic upgrade head

# Sembrar datos
python -c "import asyncio; from app.core.seed import seed_database; asyncio.run(seed_database())"

# Iniciar servidor
uvicorn app.main:app --reload
```

## Tests

Los tests usan SQLite en memoria (aiosqlite), no requieren PostgreSQL ni Redis.

```bash
# Instalar dependencias de desarrollo
pip install -e ".[dev]"

# Ejecutar tests
pytest tests/ -v --tb=short
```

Actualmente **64 tests** pasan correctamente cubriendo:

| Archivo | Tests | Cobertura |
|---|---|---|
| `test_auth.py` | 6 | Login, refresh, cambio de contraseña, 401 |
| `test_usuarios.py` | 8 | CRUD, permisos, activar/desactivar |
| `test_roles.py` | 8 | CRUD, matriz de permisos, sincronización |
| `test_clientes.py` | 8 | CRUD, documento único, paginación |
| `test_productos.py` | 8 | CRUD, IVA, SKU único, categorías |
| `test_inventario.py` | 8 | Stock, ajustes, movimientos, stock bajo |
| `test_ventas.py` | 10 | Venta atómica, anulación, stock, permisos |
| `test_dashboard.py` | 5 | KPIs, tendencias, top productos |
| `test_reportes.py` | 3 | CSV, XLSX, content-type |
| **Total** | **64** | |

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
