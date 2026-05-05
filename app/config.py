"""
═══════════════════════════════════════════════════════════════════════════
config.py — Configuración Central Tipada
═══════════════════════════════════════════════════════════════════════════

¿QUÉ HACE ESTE ARCHIVO?
  Lee las variables de entorno (del archivo .env o del sistema operativo)
  y las convierte en un objeto Python con validación de tipos.

¿POR QUÉ USAR pydantic-settings?
  1. Si olvidas una variable, te avisa AL ARRANCAR (fail-fast).
  2. Convierte strings a int/bool automáticamente.
  3. Centraliza TODA la configuración en un solo lugar.

PATRÓN SINGLETON:
  Usamos @lru_cache para que solo exista UNA instancia de Settings
  en toda la aplicación. Así evitamos leer el .env múltiples veces.
═══════════════════════════════════════════════════════════════════════════
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Cada atributo de esta clase corresponde a una variable en el .env.
    pydantic-settings las busca automáticamente (case-insensitive).
    """

    # ─── Base de Datos ────────────────────────────────────────────────
    # Valor por defecto: SQLite local para que funcione sin configurar nada.
    database_url: str = "sqlite+aiosqlite:///./app_database.db"

    # ─── JWT ──────────────────────────────────────────────────────────
    jwt_secret_key: str = "CAMBIA-ESTO-genera-una-clave-segura"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_minutes: int = 10080  # 7 días

    # ─── Aplicación ──────────────────────────────────────────────────
    app_name: str = "FastAPI Reference Backend"
    app_version: str = "1.0.0"
    debug: bool = True

    # ─── Configuración de pydantic-settings ──────────────────────────
    # Le decimos que lea el archivo .env y que ignore mayúsculas.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    """
    Devuelve la ÚNICA instancia de Settings (patrón Singleton via caché).

    ¿Por qué @lru_cache?
      Sin él, cada vez que llamamos get_settings() se crearía un objeto
      nuevo y se re-leería el .env. Con el caché, solo se lee UNA vez
      y se reutiliza la misma instancia en toda la app.
    """
    return Settings()
