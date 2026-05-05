"""
═══════════════════════════════════════════════════════════════════════════
services/auth_service.py — Lógica de Negocio de Autenticación
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES UN SERVICIO?
  Es la capa que contiene TODA la lógica de negocio. No sabe nada
  de HTTP (no maneja Request/Response), y no hace queries directas
  a la BD (eso lo hace el repositorio).

¿POR QUÉ ESTA CAPA?
  Imagina que mañana necesitas que el registro también envíe un email
  de bienvenida y registre un evento en analytics. Sin la capa de
  servicio, toda esa lógica estaría en el router, mezclada con el
  código HTTP. Aquí queda limpia y reutilizable.

PRINCIPIO: Un servicio ORQUESTA. Llama al repositorio, aplica
reglas de negocio, y devuelve resultados. Si algo falla, lanza
excepciones que el router convierte en respuestas HTTP.
═══════════════════════════════════════════════════════════════════════════
"""

from fastapi import HTTPException, status

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


class AuthService:
    """Servicio de autenticación: registro, login y refresh."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def register(
        self,
        email: str,
        password: str,
        full_name: str = "",
    ) -> User:
        """
        Registra un nuevo usuario.

        Reglas de negocio:
          1. El email no debe estar ya registrado.
          2. La contraseña se hashea ANTES de guardarla.
          3. El rol por defecto es "user" (mínimo privilegio).
        """
        # Regla 1: Verificar unicidad del email
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El email '{email}' ya está registrado.",
            )

        # Regla 2: Hashear la contraseña
        user = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
        )

        # Guardar en BD
        return await self.user_repo.create(user)

    async def login(self, email: str, password: str) -> TokenResponse:
        """
        Autentica un usuario y devuelve tokens JWT.

        Flujo:
          1. Buscar usuario por email.
          2. Verificar contraseña.
          3. Verificar que la cuenta esté activa.
          4. Generar access_token + refresh_token.

        SEGURIDAD: El mensaje de error es GENÉRICO a propósito.
        Decir "email no encontrado" vs "contraseña incorrecta" le
        dice a un atacante si el email existe en el sistema.
        """
        # Buscar usuario
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales inválidas.",  # Genérico a propósito
            )

        # Verificar contraseña
        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales inválidas.",
            )

        # Verificar cuenta activa
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cuenta desactivada. Contacta al administrador.",
            )

        # Generar tokens
        token_data = {"sub": str(user.id), "role": user.role}
        return TokenResponse(
            access_token=create_access_token(token_data),
            refresh_token=create_refresh_token(token_data),
        )

    async def refresh_access_token(
        self, refresh_token: str
    ) -> TokenResponse:
        """
        Genera un nuevo access_token usando un refresh_token válido.

        ¿Por qué verificamos el tipo "refresh"?
          Para evitar que alguien use un access_token (que podría estar
          comprometido) para obtener tokens nuevos indefinidamente.
        """
        payload = decode_token(refresh_token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token inválido o expirado.",
            )

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Se esperaba un refresh token.",
            )

        user_id = payload.get("sub")
        role = payload.get("role", "user")

        # Verificar que el usuario todavía existe y está activo
        user = await self.user_repo.get_by_id(int(user_id))
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuario no encontrado o desactivado.",
            )

        token_data = {"sub": str(user.id), "role": user.role}
        return TokenResponse(
            access_token=create_access_token(token_data),
            refresh_token=create_refresh_token(token_data),
        )
