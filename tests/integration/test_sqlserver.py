"""Contra el contenedor de SQL Server: esquema, vista y equivalencia vista T-SQL ≡ evaluador.

Ejecutar con: pytest -m sqlserver   (requiere docker compose up -d sqlserver y .env)
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from centinela.config import obtener_configuracion
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.db.migraciones import aplicar_migraciones
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import crear_motor, fabrica_sesiones
from centinela.pipeline.servicios.reglas import ServicioReglas
from centinela.pipeline.servicios.simulacion import ServicioSimulacion

pytestmark = pytest.mark.sqlserver

BASE_PRUEBAS = "centinela_pruebas"
RAIZ = Path(__file__).resolve().parents[2]

# Reglas que cubren todas las construcciones del lenguaje (incluida la división entre enteros)
REGLAS = {
    "Monto atipico extranjero": (RAIZ / "ejemplos" / "referencia.cnl").read_text(encoding="utf-8"),
    "Intentos o score": (
        "REGLA 'Intentos o score' PRIORIDAD 2:\n"
        "SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR"
    ),
    "Moneda extranjera": (
        "REGLA 'Moneda extranjera' PRIORIDAD 2:\n"
        "SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR"
    ),
    "Tarjeta nueva": (
        "SI CANAL EN ['WEB', 'APP'] Y ES_TARJETA_NUEVA == VERDADERO Y MONTO_TX > 1500 "
        "ENTONCES REVISAR"
    ),
    "Division entera": (
        "REGLA 'Division entera' PRIORIDAD 3: SI INTENTOS_1H / 2 > 1 ENTONCES REVISAR"
    ),
    "Aritmetica": (
        "REGLA 'Aritmetica' PRIORIDAD 4:\n"
        "SI (MONTO_TX - PROMEDIO_30D) * 2 > PROMEDIO_30D + 100 Y HORA_TX < 6 ENTONCES BLOQUEAR"
    ),
    "QR pequeno": (
        "REGLA 'QR pequeno' PRIORIDAD 1: SI CANAL == 'QR' Y MONTO_TX <= 200 ENTONCES PERMITIR"
    ),
}


def _url_pruebas() -> str:
    url = make_url(obtener_configuracion().url_bd)
    if url.get_backend_name() != "mssql":
        pytest.skip("La configuración no apunta a SQL Server")
    return url.set(database=BASE_PRUEBAS).render_as_string(hide_password=False)


@pytest.fixture(scope="module")
def url() -> str:
    url = _url_pruebas()
    maestro = create_engine(make_url(url).set(database="master"), isolation_level="AUTOCOMMIT")
    try:
        with maestro.connect() as conexion:
            conexion.execute(
                text(
                    f"IF DB_ID(N'{BASE_PRUEBAS}') IS NOT NULL BEGIN "
                    f"ALTER DATABASE [{BASE_PRUEBAS}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
                    f"DROP DATABASE [{BASE_PRUEBAS}]; END"
                )
            )
    except Exception as error:
        pytest.skip(f"SQL Server no disponible: {error}")
    finally:
        maestro.dispose()
    aplicar_migraciones(url)
    return url


@pytest.fixture(scope="module")
def sesion(url: str) -> Iterator[Session]:
    motor = crear_motor(url)
    with fabrica_sesiones(motor)() as sesion:
        yield sesion
    motor.dispose()


@pytest.fixture(scope="module")
def reglas(sesion: Session) -> ServicioReglas:
    return ServicioReglas(UnidadDeTrabajoSql(sesion), crear_compilador())


def _decisiones_de_la_vista(sesion: Session) -> dict[int, str]:
    filas = sesion.execute(text("SELECT tx_id, decision FROM dsl.v_decision_antifraude"))
    return {int(tx_id): decision for tx_id, decision in filas}


def _decisiones_del_evaluador(sesion: Session, simulacion_id: str) -> dict[int, str]:
    filas = sesion.execute(
        text("SELECT tx_id, decision FROM dbo.decision WHERE simulacion_id = :s"),
        {"s": simulacion_id},
    )
    return {int(tx_id): decision for tx_id, decision in filas}


# ---------------------------------------------------------------- esquema
def test_esquema_creado_por_alembic(url: str, sesion: Session) -> None:
    motor = crear_motor(url)
    tablas = set(inspect(motor).get_table_names(schema="dbo"))
    assert {
        "campo_catalogo",
        "regla",
        "compilacion",
        "diagnostico",
        "transaccion",
        "decision",
    } <= tablas
    assert "v_decision_antifraude" in inspect(motor).get_view_names(schema="dsl")
    motor.dispose()
    assert sesion.scalar(text("SELECT COUNT(*) FROM dbo.campo_catalogo")) == 10


def test_la_vista_inicial_permite_todo(sesion: Session, reglas: ServicioReglas) -> None:
    ServicioSimulacion(UnidadDeTrabajoSql(sesion), reglas).simular(50)
    assert set(_decisiones_de_la_vista(sesion).values()) == {"PERMITIR"}


# ---------------------------------------------------------------- equivalencia T-SQL ≡ evaluador
def test_vista_tsql_equivale_al_evaluador_en_10000_transacciones(
    sesion: Session, reglas: ServicioReglas
) -> None:
    for nombre, codigo in REGLAS.items():
        regla = reglas.crear(nombre, codigo)
        assert regla.id is not None, nombre
        reglas.activar(regla.id)  # cada activación vuelve a publicar la vista
    resumen = ServicioSimulacion(UnidadDeTrabajoSql(sesion), reglas).simular(10_000, 42)
    assert resumen.reglas_activas == len(REGLAS)
    assert all(cantidad > 0 for cantidad in resumen.decisiones.values())

    vista = _decisiones_de_la_vista(sesion)
    evaluador = _decisiones_del_evaluador(sesion, resumen.simulacion_id)
    assert len(vista) == len(evaluador) == 10_000
    distintas = [tx for tx in evaluador if vista[tx] != evaluador[tx]]
    assert distintas == []


def test_desactivar_una_regla_actualiza_la_vista(sesion: Session, reglas: ServicioReglas) -> None:
    for regla in reglas.listar():
        assert regla.id is not None
        reglas.desactivar(regla.id)
    assert set(_decisiones_de_la_vista(sesion).values()) == {"PERMITIR"}


def test_cada_regla_del_corpus_valido_genera_sql_ejecutable(sesion: Session) -> None:
    compilador = crear_compilador()
    for archivo in sorted((RAIZ / "tests" / "corpus" / "validas").glob("*.cnl")):
        resultado = compilador.compilar(archivo.read_text(encoding="utf-8"), ["sql"])
        sesion.execute(text(resultado.traducciones["sql"]))
        sesion.execute(text("SELECT TOP 1 decision FROM dsl.v_decision_antifraude")).all()
    sesion.rollback()


def test_los_literales_con_comilla_no_rompen_la_vista(sesion: Session) -> None:
    from centinela.backend.sql_server import TraductorSql
    from centinela.domain.ast import Comparacion, Identificador, Literal, Programa, Regla
    from centinela.domain.tipos import Accion, Posicion

    p = Posicion(1, 0)
    condicion = Comparacion(
        "==",
        Identificador("PAIS_ORIGEN", pos=p),
        Literal("x'); DROP TABLE dbo.regla;--", "CADENA", pos=p),
        pos=p,
    )
    sql = TraductorSql().traducir(
        Programa([Regla("R", None, condicion, Accion.BLOQUEAR, pos=p)], pos=p)
    )
    sesion.execute(text(sql))
    sesion.rollback()
    assert sesion.scalar(text("SELECT COUNT(*) FROM dbo.regla")) >= 0  # la tabla sigue ahí
