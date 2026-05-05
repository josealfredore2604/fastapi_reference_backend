"""
═══════════════════════════════════════════════════════════════════════════
main.py — Punto de Entrada de la Aplicación FastAPI
═══════════════════════════════════════════════════════════════════════════

Este es el archivo que Uvicorn ejecuta:
    uvicorn app.main:app --reload

¿QUÉ HACE?
  1. Crea la instancia principal de FastAPI.
  2. Configura eventos de startup (crear tablas de BD).
  3. Registra todos los routers.
  4. Define un endpoint de health check.

¿QUÉ ES UN LIFESPAN?
  Es una función que se ejecuta AL ARRANCAR y AL APAGAR la app.
  Reemplaza los antiguos @app.on_event("startup") y "shutdown".
  Todo lo que está ANTES del yield se ejecuta al arrancar.
  Todo lo que está DESPUÉS del yield se ejecuta al apagar.

═══════════════════════════════════════════════════════════════════════════
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.database import create_db_and_tables

# Importamos los modelos para que SQLModel los registre en su metadata.
# Sin esta línea, create_all() no crearía la tabla "users".
import app.models  # noqa: F401

from app.routers import auth_router, user_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Ciclo de vida de la aplicación.

    ANTES del yield (startup):
      - Creamos las tablas en la base de datos.
      - Aquí también podrías inicializar conexiones a Redis, colas, etc.

    DESPUÉS del yield (shutdown):
      - Limpieza de recursos (cerrar conexiones, pools, etc.).
    """
    print("🚀 Iniciando aplicación — Creando tablas en BD...")
    await create_db_and_tables()
    print("✅ Tablas creadas exitosamente.")

    yield  # La aplicación está corriendo y atendiendo peticiones

    print("🛑 Apagando aplicación — Limpiando recursos...")


# ─── Crear la Instancia de FastAPI ────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Arquitectura de referencia con Clean Architecture, "
        "JWT Authentication y SQLModel."
    ),
    lifespan=lifespan,
)

# ─── Registrar Routers ───────────────────────────────────────────────────
# Cada router maneja un grupo de endpoints.
# Los registramos en la app para que FastAPI los conozca.
app.include_router(auth_router.router)
app.include_router(user_router.router)


# ─── Health Check ────────────────────────────────────────────────────────
@app.get(
    "/api/v1/health",
    tags=["Sistema"],
    summary="Verificar que la API está viva",
)
async def health_check():
    """
    Endpoint básico para verificar que el servidor está funcionando.

    ¿Para qué sirve?
      - Kubernetes/Docker lo usa para saber si el container está sano.
      - Balanceadores de carga lo consultan periódicamente.
      - Monitores externos (UptimeRobot, etc.) lo pingen.
    """
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }
