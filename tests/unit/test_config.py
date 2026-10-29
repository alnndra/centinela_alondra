from centinela import __version__
from centinela.config import Configuracion


def test_version_definida() -> None:
    assert __version__ == "0.1.0"


def test_url_bd_sql_server_escapa_clave() -> None:
    conf = Configuracion(_env_file=None, mssql_sa_password="Cl@ve#1", mssql_host="db")  # type: ignore[call-arg, arg-type]
    assert conf.url_bd.startswith("mssql+pyodbc://sa:Cl%40ve%231@db:1433/centinela?driver=")
    assert "ODBC+Driver+18+for+SQL+Server" in conf.url_bd


def test_database_url_tiene_prioridad() -> None:
    conf = Configuracion(_env_file=None, database_url="sqlite:///:memory:")  # type: ignore[call-arg]
    assert conf.url_bd == "sqlite:///:memory:"
