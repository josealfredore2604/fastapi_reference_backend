"""
═══════════════════════════════════════════════════════════════════════════
routers/auth_router.py — Endpoints de Autenticación
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES UN ROUTER?
  Un router agrupa endpoints relacionados bajo un mismo prefijo.
  Esto mantiene el archivo main.py limpio y organiza la API.

RESPONSABILIDADES DE UN ROUTER (y nada más):
  1. Definir la ruta HTTP (path + método).
  2. Validar los datos de entrada (FastAPI + Pydantic lo hacen solos).
  3. Llamar al SERVICIO correspondiente.
  4. Devolver la respuesta HTTP con el status code correcto.

⚠️ Un router NUNCA debe:
  - Hacer queries a la BD directamente.
  - Contener lógica de negocio (if/else complejos).
  - Hashear contraseñas o generar tokens (eso va en security/service).

═══════════════════════════════════════════════════════════════════════════
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

# ─── Crear el Router ─────────────────────────────────────────────────────
# prefix: Todas las rutas de este router empiezan con /api/v1/auth
# tags:   Agrupa los endpoints en la documentación Swagger
router = APIRouter(prefix="/api/v1/auth", tags=["Autenticación"])


# ─── Helper: Inyección del Servicio ──────────────────────────────────────
def _get_auth_service(
    session: AsyncSession = Depends(get_session),
) -> AuthService:
    """
    Crea una instancia del AuthService con sus dependencias.

    Cadena de inyección completa:
      Request → get_session() → UserRepository(session) → AuthService(repo)

    FastAPI resuelve toda esta cadena AUTOMÁTICAMENTE gracias a Depends().
    """
    repo = UserRepository(session)
    return AuthService(repo)


# ═══════════════════════════════════════════════════════════════════════════
#  ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo usuario",
)
async def register(
    body: RegisterRequest,
    service: AuthService = Depends(_get_auth_service),
):
    """
    Crea una nueva cuenta de usuario.

    - **email**: Debe ser un email válido y único.
    - **password**: Mínimo 8 caracteres (se hashea con bcrypt).
    - **full_name**: Nombre completo (opcional).

    Retorna los datos del usuario creado (sin la contraseña).
    """
    user = await service.register(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
    )
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesión",
)
async def login(
    body: LoginRequest,
    service: AuthService = Depends(_get_auth_service),
):
    """
    Autentica un usuario y devuelve tokens JWT.

    - **access_token**: Token de corta duración para acceder a la API.
    - **refresh_token**: Token de larga duración para renovar el access.
    """
    return await service.login(email=body.email, password=body.password)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Renovar token de acceso",
)
async def refresh_token(
    body: RefreshRequest,
    service: AuthService = Depends(_get_auth_service),
):
    """
    Genera un nuevo access_token usando un refresh_token válido.
    Envía el refresh_token en el body.
    """
    return await service.refresh_access_token(body.refresh_token)
