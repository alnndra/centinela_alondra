"""Entorno de Alembic: usa la URL que recibe de migraciones.py."""

from alembic import context
from sqlalchemy import create_engine

from centinela.infrastructure.db.models import Base

config = context.config
metadata = Base.metadata


def _migrar(conexion) -> None:  # type: ignore[no-untyped-def]
    context.configure(connection=conexion, target_metadata=metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def ejecutar() -> None:
    url = config.get_main_option("sqlalchemy.url")
    assert url is not None
    if context.is_offline_mode():
        context.configure(url=url, target_metadata=metadata, literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
        return
    motor = create_engine(url)
    with motor.connect() as conexion:
        _migrar(conexion)
    motor.dispose()


ejecutar()
