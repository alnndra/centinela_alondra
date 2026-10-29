"""Motor, sesiones y creación de la base de datos."""

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker


def crear_motor(url: str) -> Engine:
    if make_url(url).get_backend_name() == "mssql":
        # fast_executemany: inserta las 10 000 transacciones de una simulación en un solo viaje
        return create_engine(url, fast_executemany=True, pool_pre_ping=True)
    return create_engine(url)


def fabrica_sesiones(motor: Engine) -> sessionmaker[Session]:
    return sessionmaker(motor, expire_on_commit=False)


def crear_base_si_no_existe(url: str) -> None:
    """SQL Server arranca solo con 'master': crea la base indicada en la URL si falta."""
    destino = make_url(url)
    if destino.get_backend_name() != "mssql" or not destino.database:
        return
    nombre = destino.database
    if not nombre.replace("_", "").isalnum():
        raise ValueError(f"Nombre de base de datos no válido: {nombre!r}")
    maestro = create_engine(destino.set(database="master"), isolation_level="AUTOCOMMIT")
    with maestro.connect() as conexion:
        conexion.execute(text(f"IF DB_ID(N'{nombre}') IS NULL CREATE DATABASE [{nombre}]"))
    maestro.dispose()
