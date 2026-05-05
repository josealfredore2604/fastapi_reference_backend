"""
═══════════════════════════════════════════════════════════════════════════
models/user.py — Modelo de la tabla "users" en la Base de Datos
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES SQLModel?
  SQLModel es una librería creada por el mismo autor de FastAPI
  (Sebastián Ramírez / tiangolo). Combina lo mejor de:

  • SQLAlchemy → ORM robusto para definir tablas y hacer queries.
  • Pydantic   → Validación de datos y serialización JSON.

  Un modelo SQLModel con `table=True` es SIMULTÁNEAMENTE:
    - Una tabla en la base de datos.
    - Un schema Pydantic para validación.

¿POR QUÉ `table=True`?
  Sin `table=True`, SQLModel se comporta como un schema Pydantic puro
  (sin tabla en BD). Con `table=True`, crea la tabla real en la BD.
  Esto es confuso al principio pero muy poderoso una vez que lo entiendes.

═══════════════════════════════════════════════════════════════════════════
"""

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    """
    Tabla "users" en la base de datos.

    Cada atributo de esta clase es una COLUMNA en la tabla.
    SQLModel infiere el tipo SQL a partir del tipo Python:
      str  → VARCHAR/TEXT
      int  → INTEGER
      bool → BOOLEAN
      datetime → TIMESTAMP
    """

    # ─── Clave primaria ──────────────────────────────────────────────
    # default=None le dice a SQLModel que la BD generará el valor.
    # primary_key=True crea un índice único automáticamente.
    id: int | None = Field(default=None, primary_key=True)

    # ─── Datos del usuario ───────────────────────────────────────────
    # index=True crea un índice para búsquedas rápidas por email.
    # unique=True impide que dos usuarios tengan el mismo email.
    email: str = Field(index=True, unique=True)

    # El hash de la contraseña. NUNCA almacenamos el texto plano.
    hashed_password: str

    # Nombre completo del usuario (opcional).
    full_name: str = Field(default="")

    # ─── Control de acceso ───────────────────────────────────────────
    # Rol del usuario: "user" o "admin".
    # El valor por defecto es "user" (principio de mínimo privilegio).
    role: str = Field(default="user")

    # Flag para desactivar cuentas sin eliminarlas (soft-delete).
    is_active: bool = Field(default=True)

    # ─── Auditoría ──────────────────────────────────────────────────
    # Registramos CUÁNDO se creó y modificó cada registro.
    # Esto es una buena práctica en cualquier sistema de producción.
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
