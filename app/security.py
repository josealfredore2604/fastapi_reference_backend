"""
═══════════════════════════════════════════════════════════════════════════
security.py — Seguridad: JWT + Hashing de Contraseñas
═══════════════════════════════════════════════════════════════════════════

CONCEPTOS CLAVE PARA JUNIORS:

── JWT (JSON Web Token) ────────────────────────────────────────────────
Un JWT es una cadena codificada (NO encriptada) que contiene información
del usuario. Se divide en 3 partes separadas por puntos:

    HEADER.PAYLOAD.SIGNATURE

• HEADER:    Algoritmo usado (HS256) y tipo (JWT).
• PAYLOAD:   Datos del usuario (id, email, rol, expiración).
             ⚠️ Cualquiera puede LEER el payload (está en Base64).
             NUNCA pongas contraseñas u otros secretos aquí.
• SIGNATURE: Firma digital creada con tu SECRET_KEY.
             Esto es lo que GARANTIZA que nadie alteró el token.

── ¿POR QUÉ HS256? ────────────────────────────────────────────────────
HMAC-SHA256 (HS256) es un algoritmo simétrico: la misma clave que
firma el token es la que lo verifica. Es perfecto cuando tu API es
la única que genera Y valida tokens (arquitectura monolítica).

Si tuvieras microservicios donde un servicio genera y OTROS verifican,
usarías RS256 (asimétrico: clave privada firma, clave pública verifica).

── BCRYPT PARA CONTRASEÑAS ─────────────────────────────────────────────
Bcrypt es un algoritmo de hashing LENTO A PROPÓSITO. ¿Por qué?
Si un atacante roba tu base de datos, necesitaría AÑOS para revertir
los hashes. Un algoritmo rápido (como MD5) se rompe en minutos.

Bcrypt además añade "salt" automáticamente: un valor aleatorio que
hace que dos usuarios con la misma contraseña tengan hashes DISTINTOS.

═══════════════════════════════════════════════════════════════════════════
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import get_settings

settings = get_settings()

# ─── Contexto de Hashing ─────────────────────────────────────────────────
# schemes=["bcrypt"]  → Usamos bcrypt como algoritmo principal.
# deprecated="auto"   → Si en el futuro cambiamos de algoritmo, passlib
#                        re-hashea automáticamente los passwords viejos
#                        cuando el usuario hace login.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ═══════════════════════════════════════════════════════════════════════════
#  FUNCIONES DE CONTRASEÑAS
# ═══════════════════════════════════════════════════════════════════════════


def hash_password(plain_password: str) -> str:
    """
    Convierte una contraseña en texto plano a un hash bcrypt.

    Ejemplo:
        "mi_password_123" → "$2b$12$LJ3m4ys..."

    ¿Cuándo se usa?
        Al REGISTRAR un usuario nuevo o al cambiar contraseña.

    ¿Es reversible?
        NO. Esa es la gracia: ni siquiera TÚ puedes recuperar la
        contraseña original a partir del hash. Solo puedes VERIFICAR
        si una contraseña coincide con el hash.
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Compara una contraseña en texto plano contra un hash almacenado.

    Retorna True si coinciden, False si no.

    ¿Cuándo se usa?
        Al hacer LOGIN: el usuario envía su contraseña, la hasheamos
        internamente y comparamos con el hash guardado en la BD.

    IMPORTANTE: La comparación es "timing-safe" (resistente a ataques
    de temporización). passlib se encarga de esto automáticamente.
    """
    return pwd_context.verify(plain_password, hashed_password)


# ═══════════════════════════════════════════════════════════════════════════
#  FUNCIONES DE JWT
# ═══════════════════════════════════════════════════════════════════════════


def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Genera un token JWT de ACCESO (corta duración).

    Parámetros:
        data: Diccionario con los "claims" (datos) a incluir en el token.
              Típicamente: {"sub": user_id, "role": "admin"}
        expires_delta: Tiempo de vida del token. Si no se pasa, usa el
                       valor de la configuración.

    ¿Qué es el claim "sub"?
        "sub" (subject) es un campo estándar de JWT que identifica al
        usuario. Usamos el user_id como subject.

    ¿Qué es el claim "exp"?
        "exp" (expiration) es la fecha/hora en que el token deja de ser
        válido. Después de esta fecha, el servidor rechazará el token
        automáticamente.

    ¿Qué es el claim "type"?
        Un claim personalizado nuestro para distinguir entre tokens
        de acceso y de refresco. Esto evita que alguien use un
        refresh_token donde se espera un access_token.
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        )

    # Añadimos los claims estándar y personalizados
    to_encode.update({
        "exp": expire,       # Expiración (estándar JWT)
        "type": "access",    # Tipo de token (personalizado)
    })

    # jwt.encode firma el payload con nuestra SECRET_KEY
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Genera un token JWT de REFRESCO (larga duración).

    ¿Para qué sirve el refresh token?
      El access_token dura poco (30 min). Cuando expira, el frontend
      envía el refresh_token para obtener un access_token NUEVO sin
      que el usuario tenga que volver a escribir su contraseña.

    ¿Por qué separar access y refresh?
      SEGURIDAD. Si alguien roba tu access_token, solo tiene 30 min.
      El refresh_token se envía con menos frecuencia y se puede
      invalidar fácilmente (revocación).
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_refresh_token_expire_minutes
    )
    to_encode.update({
        "exp": expire,
        "type": "refresh",
    })
    return jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_token(token: str) -> dict | None:
    """
    Decodifica y VALIDA un token JWT.

    ¿Qué valida?
      1. Que la firma sea correcta (nadie alteró el contenido).
      2. Que el token no haya expirado (claim "exp").
      3. Que el algoritmo sea el esperado (previene ataques de
         "algorithm confusion").

    Retorna:
      - El payload (diccionario) si el token es válido.
      - None si es inválido o expirado.

    ¿Por qué retornar None en vez de lanzar excepción?
      Para que la capa superior (dependencies.py) decida QUÉ error
      HTTP devolver. Esta función solo se encarga de criptografía.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        return payload
    except JWTError:
        # JWTError cubre: token expirado, firma inválida, formato roto, etc.
        return None
