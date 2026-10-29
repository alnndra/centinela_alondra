"""Aplica las migraciones de Alembic desde código (sin alembic.ini)."""

from pathlib import Path

from alembic import command
from alembic.config import Config

from centinela.infrastructure.db.session import crear_base_si_no_existe

CARPETA = Path(__file__).resolve().parent / "migrations"


def configuracion_alembic(url: str) -> Config:
    config = Config()
    config.set_main_option("script_location", str(CARPETA))
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return config


def aplicar_migraciones(url: str, revision: str = "head") -> None:
    crear_base_si_no_existe(url)
    command.upgrade(configuracion_alembic(url), revision)


def revertir_migraciones(url: str, revision: str = "base") -> None:
    command.downgrade(configuracion_alembic(url), revision)
