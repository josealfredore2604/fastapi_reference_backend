# 🏗️ FastAPI Reference Backend — Arquitectura Limpia

> **Una base de código de nivel producción diseñada para ser el mejor material
> de estudio y plantilla profesional posible.**

---

## 📐 Arquitectura del Proyecto

Este proyecto implementa una **Arquitectura Limpia (Clean Architecture)**
organizada en capas con responsabilidades bien definidas. Cada capa solo
conoce a la capa inmediatamente inferior, nunca al revés:

```
📨 Request HTTP
     │
     ▼
┌─────────────┐   Capa 1: ROUTERS (Controllers)
│  routers/   │   Recibe la petición HTTP, valida entrada y delega.
└──────┬──────┘   NO contiene lógica de negocio.
       │
       ▼
┌─────────────┐   Capa 2: SERVICES (Casos de Uso)
│  services/  │   Contiene TODA la lógica de negocio.
└──────┬──────┘   Orquesta repositorios, aplica reglas, lanza errores.
       │
       ▼
┌──────────────┐  Capa 3: REPOSITORIES (Acceso a Datos)
│ repositories/│  Habla con la base de datos.
└──────┬───────┘  Abstrae las queries SQL detrás de métodos claros.
       │
       ▼
┌─────────────┐   Capa 4: MODELS (Entidades)
│   models/   │   Define las tablas de la BD con SQLModel.
└─────────────┘   Son la fuente de verdad del dominio.

Transversal:
┌─────────────┐
│  schemas/   │   DTOs (Data Transfer Objects) — lo que entra y sale
│  security/  │   JWT, hashing, permisos
│  config/    │   Variables de entorno tipadas
└─────────────┘
```

### ¿Por qué esta arquitectura?

| Beneficio | Explicación |
|-----------|-------------|
| **Testeable** | Puedes probar cada capa aislada con mocks |
| **Mantenible** | Cambiar la BD no toca la lógica de negocio |
| **Escalable** | Agregar features es crear archivos, no modificar existentes |
| **Profesional** | Es el estándar en equipos de ingeniería serios |

---

## 🚀 Instalación Paso a Paso

### Prerrequisitos

- **Python 3.12+** instalado en tu sistema.
- **uv** (gestor de paquetes ultrarrápido).

#### Instalar `uv`

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell como Administrador)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Configurar el Proyecto

```bash
# 1. Clona o descarga el proyecto
cd fastapi_reference_backend

# 2. Crea el entorno virtual e instala dependencias (un solo comando)
uv sync --extra dev

# 3. Configura las variables de entorno
cp .env.example .env
# Edita .env y cambia JWT_SECRET_KEY por una clave segura
```

### Levantar el Servidor

#### 🐧 Linux / 🍎 macOS
```bash
# Opción A — Con uv run (recomendado, activa el venv automáticamente):
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Opción B — Activando el venv manualmente:
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 🪟 Windows (CMD)
```cmd
:: Opción A — Con uv run:
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

:: Opción B — Activando el venv manualmente:
.venv\Scripts\activate.bat
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 🪟 Windows (PowerShell)
```powershell
# Opción A — Con uv run:
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Opción B — Activando el venv manualmente:
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Verificar que Funciona

Abre tu navegador en:
- **Swagger UI (interactivo):** http://localhost:8000/docs
- **ReDoc (documentación):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/api/v1/health

---

## 🔐 Flujo de Autenticación

```
1. POST /api/v1/auth/register   →  Crear cuenta (se hashea la contraseña)
2. POST /api/v1/auth/login       →  Recibir access_token + refresh_token
3. GET  /api/v1/users/me         →  Enviar token en header Authorization
4. POST /api/v1/auth/refresh     →  Renovar token antes de que expire
```

El header de autorización se envía así:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

### Roles Disponibles

| Rol | Permisos |
|-----|----------|
| `user` | CRUD sobre sus propios datos |
| `admin` | Todo lo anterior + gestión de todos los usuarios |

---

## 🧪 Ejecutar Tests

```bash
uv run pytest -v
```

---

## 📁 Estructura de Carpetas

```
fastapi_reference_backend/
├── app/
│   ├── __init__.py
│   ├── main.py              ← Punto de entrada de la aplicación
│   ├── config.py            ← Configuración tipada desde .env
│   ├── database.py          ← Conexión y sesiones de BD
│   ├── security.py          ← JWT + hashing de contraseñas
│   ├── dependencies.py      ← Inyección de dependencias (Depends)
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py          ← Modelo SQLModel de la tabla "users"
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py          ← DTOs para login/register/tokens
│   │   └── user.py          ← DTOs para respuestas de usuario
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── user_repository.py ← Queries a la BD
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py  ← Lógica de autenticación
│   │   └── user_service.py  ← Lógica de negocio de usuarios
│   └── routers/
│       ├── __init__.py
│       ├── auth_router.py   ← Endpoints de auth
│       └── user_router.py   ← Endpoints de usuarios (protegidos)
├── tests/
│   ├── __init__.py
│   └── test_health.py
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```
