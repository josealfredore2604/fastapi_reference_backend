"""
═══════════════════════════════════════════════════════════════════════════
routers/user_router.py — Endpoints de Usuarios (Protegidos con JWT)
═══════════════════════════════════════════════════════════════════════════

TODOS los endpoints de este router requieren autenticación.
Algunos además requieren rol de administrador.

¿CÓMO SE PROTEGE UN ENDPOINT?
  Añadiendo `current_user = Depends(get_current_user)` como parámetro.
  FastAPI ejecuta automáticamente:
    1. Extrae el token del header Authorization.
    2. Lo decodifica y valida.
    3. Devuelve los datos del usuario autenticado.
  Si el token es inválido, FastAPI responde 401 SIN ejecutar tu función.

═══════════════════════════════════════════════════════════════════════════
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_current_admin, get_current_user
from app.repositories.user_repository import UserRepository
from app.schemas.auth import MessageResponse
from app.schemas.user import UserResponse, UserUpdateRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["Usuarios"])


def _get_user_service(
    session: AsyncSession = Depends(get_session),
) -> UserService:
    """Inyecta el UserService con su repositorio."""
    repo = UserRepository(session)
    return UserService(repo)


# ═══════════════════════════════════════════════════════════════════════════
#  ENDPOINTS PARA USUARIOS AUTENTICADOS
# ═══════════════════════════════════════════════════════════════════════════


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Obtener mi perfil",
)
async def get_my_profile(
    current_user: dict = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
):
    """
    Devuelve los datos del usuario autenticado.

    Nota: current_user es un dict con {user_id, role} extraído del JWT.
    Luego buscamos el usuario completo en la BD para devolver todos sus
    datos actualizados.
    """
    return await service.get_user_by_id(current_user["user_id"])


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Actualizar mi perfil",
)
async def update_my_profile(
    body: UserUpdateRequest,
    current_user: dict = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
):
    """
    Actualiza los datos del usuario autenticado.

    ¿POR QUÉ PATCH Y NO PUT?
      PATCH = Actualización parcial (solo los campos que envías).
      PUT   = Reemplazo total (envías TODOS los campos).
      PATCH es más práctico para actualizaciones de perfil.
    """
    return await service.update_user(
        user_id=current_user["user_id"],
        full_name=body.full_name,
        email=body.email,
    )


# ═══════════════════════════════════════════════════════════════════════════
#  ENDPOINTS SOLO PARA ADMINISTRADORES
# ═══════════════════════════════════════════════════════════════════════════


@router.get(
    "/",
    response_model=list[UserResponse],
    summary="Listar todos los usuarios (admin)",
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(get_current_admin),  # ← Solo admins
    service: UserService = Depends(_get_user_service),
):
    """
    Lista todos los usuarios con paginación.

    Nota: Usa `get_current_admin` en lugar de `get_current_user`.
    Esto añade una verificación extra del rol después de validar el token.
    """
    return await service.list_users(skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Obtener un usuario por ID (admin)",
)
async def get_user(
    user_id: int,
    current_user: dict = Depends(get_current_admin),
    service: UserService = Depends(_get_user_service),
):
    """Obtiene los datos de cualquier usuario por su ID. Solo admins."""
    return await service.get_user_by_id(user_id)


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Eliminar un usuario (admin)",
)
async def delete_user(
    user_id: int,
    current_user: dict = Depends(get_current_admin),
    service: UserService = Depends(_get_user_service),
):
    """Elimina un usuario permanentemente. Solo admins."""
    await service.delete_user(user_id)
    return MessageResponse(message=f"Usuario {user_id} eliminado.")
