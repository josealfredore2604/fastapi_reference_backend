"""
═══════════════════════════════════════════════════════════════════════════
repositories/user_repository.py — Acceso a Datos de Usuarios
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES UN REPOSITORIO?
  Es una clase que ABSTRAE todas las operaciones de base de datos.
  El servicio (capa superior) no sabe si estás usando SQLite, Postgres,
  MongoDB o un archivo CSV. Solo llama métodos como:
    repo.get_by_email("juan@mail.com")

¿POR QUÉ ESTA SEPARACIÓN?
  1. Si cambias de base de datos, solo tocas ESTE archivo.
  2. En tests, puedes crear un FakeUserRepository en memoria.
  3. Las queries complejas quedan encapsuladas en un solo lugar.

PATRÓN UTILIZADO: Repository Pattern
  Cada entidad (User, Product, Order) tiene su propio repositorio.
  Cada repositorio recibe una sesión de BD por constructor.
═══════════════════════════════════════════════════════════════════════════
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.user import User


class UserRepository:
    """
    Repositorio para operaciones CRUD sobre la tabla 'users'.

    Recibe una sesión de BD en el constructor. Esto se llama
    "inyección de dependencias manual" — la sesión se crea FUERA
    del repositorio y se le pasa como argumento.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: int) -> User | None:
        """
        Busca un usuario por su ID (clave primaria).
        Retorna None si no existe.
        """
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        """
        Busca un usuario por su email.

        ¿Por qué usamos select() en vez de session.get()?
          session.get() solo busca por clave primaria (id).
          Para buscar por CUALQUIER otro campo, necesitamos una query
          con select() y where().
        """
        statement = select(User).where(User.email == email)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> list[User]:
        """
        Lista usuarios con paginación.

        ¿Qué son skip y limit?
          skip  = cuántos registros saltar (para páginas > 1).
          limit = cuántos registros devolver (tamaño de página).

          Ejemplo: Página 3 con 20 por página → skip=40, limit=20
        """
        statement = select(User).offset(skip).limit(limit)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def create(self, user: User) -> User:
        """
        Inserta un nuevo usuario en la BD.

        Flujo:
          1. session.add()    → Marca el objeto para inserción.
          2. session.commit() → Ejecuta el INSERT en la BD.
          3. session.refresh()→ Recarga el objeto con datos generados
                                por la BD (como el id autoincremental).
        """
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update(self, user: User) -> User:
        """
        Actualiza un usuario existente.

        ¿Cómo funciona?
          1. Obtienes el objeto (ya está "tracked" por la sesión).
          2. Modificas sus atributos en Python.
          3. Llamas session.commit() y SQLAlchemy genera el UPDATE
             automáticamente con SOLO los campos que cambiaron.
        """
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        """Elimina un usuario de la BD (hard delete)."""
        await self.session.delete(user)
        await self.session.commit()
