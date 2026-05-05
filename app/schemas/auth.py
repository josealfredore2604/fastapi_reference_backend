"""
═══════════════════════════════════════════════════════════════════════════
schemas/auth.py — DTOs para Autenticación
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES UN DTO (Data Transfer Object)?
  Es un objeto cuyo ÚNICO propósito es transportar datos entre capas.
  Define EXACTAMENTE qué campos acepta una petición o devuelve una
  respuesta. NO tiene lógica de negocio.

¿POR QUÉ NO USAR EL MODELO DIRECTAMENTE?
  Porque el modelo User tiene campos que NUNCA deberían exponerse
  en la API (como hashed_password). Los DTOs actúan como "filtros"
  que controlan qué entra y qué sale.

  Modelo → Tiene TODO (incluido hashed_password, is_active, etc.)
  Schema → Solo tiene lo que el CLIENTE necesita ver o enviar.

═══════════════════════════════════════════════════════════════════════════
"""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Lo que el cliente envía para REGISTRARSE."""

    email: EmailStr  # Pydantic valida que sea un email real
    password: str = Field(min_length=8, description="Mínimo 8 caracteres")
    full_name: str = Field(default="", max_length=100)


class LoginRequest(BaseModel):
    """Lo que el cliente envía para hacer LOGIN."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Lo que el servidor devuelve tras un login exitoso."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # Estándar OAuth2


class RefreshRequest(BaseModel):
    """Lo que el cliente envía para renovar su token."""

    refresh_token: str


class MessageResponse(BaseModel):
    """Respuesta genérica con un mensaje de texto."""

    message: str
