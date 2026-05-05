"""
═══════════════════════════════════════════════════════════════════════════
database.py — Conexión a la Base de Datos y Manejo de Sesiones
═══════════════════════════════════════════════════════════════════════════

CONCEPTOS CLAVE PARA JUNIORS:

1. ENGINE (Motor):
   Es la "fábrica de conexiones" a tu base de datos.
   Piensa en él como el cable que conecta tu app con la BD.
   Se crea UNA SOLA VEZ al arrancar la aplicación.

2. SESSION (Sesión):
   Es una "conversación" temporal con la BD.
   Se abre cuando llega una petición HTTP, y se cierra al responder.
   Dentro de una sesión puedes hacer queries, insertar datos, etc.
   Si algo falla, la sesión hace ROLLBACK automáticamente.

3. ASYNC (Asíncrono):
   Usamos async porque FastAPI es asíncrono. Esto significa que
   mientras una query espera respuesta de la BD, el servidor puede
   atender OTRAS peticiones. Resultado: mayor rendimiento.

4. ¿POR QUÉ SQLite PARA DESARROLLO?
   - No necesitas instalar nada extra.
   - Se crea un archivo .db en la raíz del proyecto.
   - Para producción, solo cambias la URL en .env a PostgreSQL.

═══════════════════════════════════════════════════════════════════════════
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.config import get_settings

# ─── Leer la configuración ────────────────────────────────────────────────
settings = get_settings()

# ─── Crear el Engine (Motor) ──────────────────────────────────────────────
# echo=True  → Imprime las queries SQL en consola (útil para aprender).
#              DESACTIVA esto en producción (echo=False).
#
# connect_args → Específico de SQLite: permite que múltiples hilos
#                compartan la misma conexión. PostgreSQL NO necesita esto.
_connect_args = {}
if "sqlite" in settings.database_url:
    _connect_args = {"check_same_thread": False}

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    connect_args=_connect_args,
)

# ─── Fábrica de Sesiones ──────────────────────────────────────────────────
# sessionmaker crea una "plantilla" para generar sesiones.
# Cada vez que necesitemos hablar con la BD, crearemos una sesión a partir
# de esta plantilla.
async_session_maker = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Los objetos siguen accesibles después de commit
)


async def create_db_and_tables() -> None:
    """
    Crea todas las tablas definidas en los modelos SQLModel.

    ¿Cuándo se ejecuta?
      Al arrancar la aplicación (evento "startup" en main.py).
      Si la tabla ya existe, NO la sobreescribe (es idempotente).

    ¿Es esto suficiente para producción?
      NO. En producción se usan migraciones con Alembic para
      evolucionar el esquema sin perder datos. Esto es solo para
      desarrollo rápido.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Generador asíncrono que provee una sesión de BD por cada petición.

    ¿CÓMO SE USA?
      FastAPI la inyecta automáticamente en tus funciones gracias a
      Depends(get_session). No la llamas directamente.

    ¿QUÉ HACE EL yield?
      1. ANTES del yield → Crea y entrega la sesión al endpoint.
      2. DESPUÉS del yield → Cierra la sesión limpiamente.
      Esto es el patrón "context manager" de Python.

    ¿Y SI HAY UN ERROR?
      El bloque finally SIEMPRE cierra la sesión, incluso si el
      endpoint lanza una excepción. Esto evita "connection leaks"
      (conexiones abiertas que nadie cierra).
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()
