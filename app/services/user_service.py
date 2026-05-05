"""
═══════════════════════════════════════════════════════════════════════════
services/user_service.py — Lógica de Negocio de Usuarios
═══════════════════════════════════════════════════════════════════════════
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:
    """Servicio para operaciones sobre usuarios."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def get_user_by_id(self, user_id: int) -> User:
        """Obtiene un usuario por ID o lanza 404."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado.",
            )
        return user

    async def list_users(
        self, skip: int = 0, limit: int = 100
    ) -> list[User]:
        """Lista usuarios con paginación (solo admins)."""
        return await self.user_repo.get_all(skip=skip, limit=limit)

    async def update_user(
        self,
        user_id: int,
        full_name: str | None = None,
        email: str | None = None,
    ) -> User:
        """
        Actualiza el perfil de un usuario.

        Solo se modifican los campos que el cliente envía (parcial).
        Los campos con valor None se ignoran.
        """
        user = await self.get_user_by_id(user_id)

        if full_name is not None:
            user.full_name = full_name

        if email is not None:
            # Verificar que el nuevo email no esté en uso
            existing = await self.user_repo.get_by_email(email)
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Ese email ya está en uso por otro usuario.",
                )
            user.email = email

        user.updated_at = datetime.now(timezone.utc)
        return await self.user_repo.update(user)

    async def delete_user(self, user_id: int) -> None:
        """Elimina un usuario permanentemente."""
        user = await self.get_user_by_id(user_id)
        await self.user_repo.delete(user)
