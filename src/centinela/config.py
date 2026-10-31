"""Configuración de la aplicación leída desde variables de entorno o `.env`."""

from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Parámetros de ejecución. Los secretos solo viven en `.env` (no versionado)."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    entorno: str = "desarrollo"

    mssql_host: str = "localhost"
    mssql_port: int = 1433
    mssql_db: str = "centinela"
    mssql_user: str = "sa"
    mssql_sa_password: SecretStr = SecretStr("")
    odbc_driver: str = "ODBC Driver 18 for SQL Server"
    database_url: str | None = None

    api_cors_origins: list[str] = ["http://localhost:5173"]
    # Regex opcional de orígenes permitidos (p. ej. las vistas previas de Vercel).
    api_cors_origin_regex: str | None = None
    max_tamano_archivo_bytes: int = 1_048_576

    @property
    def url_bd(self) -> str:
        """URL de SQLAlchemy; `DATABASE_URL` tiene prioridad (p. ej. SQLite en pruebas)."""
        if self.database_url:
            return self.database_url
        clave = quote_plus(self.mssql_sa_password.get_secret_value())
        driver = quote_plus(self.odbc_driver)
        return (
            f"mssql+pyodbc://{self.mssql_user}:{clave}@{self.mssql_host}:{self.mssql_port}"
            f"/{self.mssql_db}?driver={driver}&TrustServerCertificate=yes"
        )


@lru_cache
def obtener_configuracion() -> Configuracion:
    """Devuelve la configuración única del proceso."""
    return Configuracion()
