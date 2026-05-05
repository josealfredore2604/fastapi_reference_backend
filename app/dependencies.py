"""
═══════════════════════════════════════════════════════════════════════════
dependencies.py — Inyección de Dependencias para FastAPI
═══════════════════════════════════════════════════════════════════════════

¿QUÉ ES LA INYECCIÓN DE DEPENDENCIAS?
  Es un patrón donde las funciones DECLARAN lo que necesitan, y el
  framework se lo PROVEE automáticamente. En FastAPI se hace con
  Depends().

  Ejemplo:  async def mi_endpoint(user = Depends(get_current_user))
            FastAPI ejecuta get_current_user() ANTES del endpoint
            y le pasa el resultado como argumento.

¿POR QUÉ ES IMPORTANTE?
  1. REUTILIZACIÓN: La lógica de autenticación se escribe UNA vez.
  2. TESTABILIDAD: En tests, puedes reemplazar dependencias con mocks.
  3. COMPOSICIÓN: Las dependencias pueden depender de OTRAS dependencias.
     get_current_admin → depende de → get_current_user → depende de →
     OAuth2 scheme → depende de → el header Authorization.

═══════════════════════════════════════════════════════════════════════════
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.security import decode_token

# ─── Esquema OAuth2 ──────────────────────────────────────────────────────
# OAuth2PasswordBearer le dice a FastAPI:
#   "Busca un token Bearer en el header Authorization de cada petición."
#
# tokenUrl es la ruta donde el cliente OBTIENE el token (login).
# FastAPI usa esta info para generar la UI de Swagger correctamente.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    Dependencia que extrae y valida el usuario del token JWT.

    Flujo:
      1. FastAPI extrae el token del header "Authorization: Bearer xxx".
      2. Decodificamos el token con decode_token().
      3. Verificamos que sea un token de ACCESO (no de refresco).
      4. Extraemos el user_id y el rol del payload.
      5. Retornamos un dict con la info del usuario autenticado.

    Si algo falla → 401 Unauthorized.
    """
    # Decodificar el token (valida firma + expiración)
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verificar que sea un access_token, no un refresh_token
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tipo de token inválido. Se esperaba un access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extraer el identificador del usuario (claim "sub")
    user_id: str | None = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token no contiene identificador de usuario.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "user_id": int(user_id),
        "role": payload.get("role", "user"),
    }


async def get_current_admin(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Dependencia que EXIGE que el usuario sea administrador.

    Esta dependencia SE COMPONE sobre get_current_user:
      1. Primero se ejecuta get_current_user (valida el token).
      2. Luego verificamos que el rol sea "admin".

    Si no es admin → 403 Forbidden (diferente de 401).

    ¿Cuál es la diferencia entre 401 y 403?
      401 = "No sé quién eres" (no autenticado).
      403 = "Sé quién eres, pero no tienes permiso" (no autorizado).
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren privilegios de administrador.",
        )
    return current_user
