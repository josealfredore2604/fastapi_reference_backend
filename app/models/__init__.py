"""
Paquete de modelos de base de datos.

Importamos todos los modelos aquí para que SQLModel.metadata.create_all()
los detecte automáticamente al crear las tablas.
"""
from app.models.user import User  # noqa: F401
