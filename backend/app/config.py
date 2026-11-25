"""Configuración del sistema leída de variables de entorno (.env)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Base de datos (PostgreSQL 16 levantado con Docker Compose)
    database_url: str = "postgresql+psycopg://capitalhumano:capitalhumano@localhost:5432/evaluaciones"

    # Token de sesión (PyJWT)
    jwt_secret: str = "cambiar-este-secreto-en-produccion"
    jwt_algoritmo: str = "HS256"
    jwt_minutos_expiracion: int = 480

    # LDAP de la organización (CU001)
    ldap_modo: str = "mock"  # "mock" | "real"
    ldap_servidor: str = "ldap://localhost:389"
    ldap_dn_usuario: str = "uid={usuario},ou=consultores,dc=capitalhumano,dc=com"
    # Usuarios de prueba para el modo mock: "USUARIO:contraseña,USUARIO2:contraseña2"
    ldap_usuarios_mock: str = "CONSULTOR:consultor123,ADMIN:admin123"

    # Sistemas externos (esqueletos, ver infraestructura/)
    ia_url: str = "http://localhost:9001"
    candidatos_url: str = "http://localhost:9002"

    # Carga de datos de ejemplo al iniciar si la base está vacía
    cargar_datos_ejemplo: bool = True

    # Orígenes permitidos para el frontend
    cors_origenes: str = "http://localhost:5173"


@lru_cache
def get_settings() -> Settings:
    return Settings()
