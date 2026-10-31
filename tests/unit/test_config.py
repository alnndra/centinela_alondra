import pytest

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


def test_cors_acepta_los_despliegues_de_vercel_por_expresion_regular(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from fastapi.testclient import TestClient

    from centinela.api.main import crear_app
    from centinela.config import obtener_configuracion

    monkeypatch.setenv("API_CORS_ORIGIN_REGEX", r"https://centinela-.*\.vercel\.app")
    obtener_configuracion.cache_clear()
    try:
        cliente = TestClient(crear_app())
    finally:
        obtener_configuracion.cache_clear()

    def preflight(origen: str) -> str | None:
        r = cliente.options(
            "/api/v1/compilar",
            headers={"Origin": origen, "Access-Control-Request-Method": "POST"},
        )
        return r.headers.get("access-control-allow-origin")

    assert preflight("https://centinela-git-main-sebas.vercel.app") == (
        "https://centinela-git-main-sebas.vercel.app"
    )
    assert preflight("https://otro-sitio.vercel.app") is None
