"""
═══════════════════════════════════════════════════════════════════════════
schemas/user.py — DTOs para Usuarios
═══════════════════════════════════════════════════════════════════════════
"""

from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserResponse(BaseModel):
    """
    Lo que el servidor devuelve cuando el cliente pide datos de un usuario.

    NOTA: NO incluye hashed_password. Esto es intencional.
    Nunca expongas datos sensibles en las respuestas de la API.
    """

    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    # model_config con from_attributes=True permite crear este schema
    # directamente desde un objeto SQLModel (ORM mode).
    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    """Campos que un usuario puede actualizar de su perfil."""

    full_name: str | None = None
    email: EmailStr | None = None
