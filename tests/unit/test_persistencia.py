"""Persistencia sobre SQLite: migraciones, repositorios, reglas, simulación y métricas."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from centinela.domain.catalogo import CATALOGO
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.db.mapeo import dominio_a_json, dominio_desde_json
from centinela.infrastructure.db.migraciones import aplicar_migraciones, revertir_migraciones
from centinela.infrastructure.db.models import DecisionModelo, DiagnosticoModelo, TransaccionModelo
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import (
    crear_base_si_no_existe,
    crear_motor,
    fabrica_sesiones,
)
from centinela.pipeline.servicios.demo import REGLAS_DEMO, sembrar_demo
from centinela.pipeline.servicios.estadistica import percentil
from centinela.pipeline.servicios.metricas import ServicioMetricas
from centinela.pipeline.servicios.puertos import EstadoRegla
from centinela.pipeline.servicios.reglas import (
    VISTA_SIN_REGLAS,
    ReglaDuplicadaError,
    ReglaNoActivableError,
    ReglaNoEncontradaError,
    ServicioReglas,
)
from centinela.pipeline.servicios.simulacion import ServicioSimulacion
from centinela.semantic.symbol_table import TablaSimbolos

REFERENCIA = (Path(__file__).resolve().parents[2] / "ejemplos" / "referencia.cnl").read_text(
    encoding="utf-8"
)
INTENTOS = "REGLA 'Intentos' PRIORIDAD 2: SI INTENTOS_1H >= 5 ENTONCES REVISAR"
E02 = "SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR"
TABLAS = {"campo_catalogo", "regla", "compilacion", "diagnostico", "transaccion", "decision"}


@pytest.fixture
def url(tmp_path: Path) -> str:
    url = f"sqlite:///{(tmp_path / 'centinela.db').as_posix()}"
    aplicar_migraciones(url)
    return url


@pytest.fixture
def sesion(url: str) -> Iterator[Session]:
    motor = crear_motor(url)
    with fabrica_sesiones(motor)() as sesion:
        yield sesion
    motor.dispose()


@pytest.fixture
def uow(sesion: Session) -> UnidadDeTrabajoSql:
    return UnidadDeTrabajoSql(sesion)


@pytest.fixture
def reglas(uow: UnidadDeTrabajoSql) -> ServicioReglas:
    return ServicioReglas(uow, crear_compilador())


# ---------------------------------------------------------------- migraciones y catálogo
def test_la_migracion_crea_las_seis_tablas_y_siembra_el_catalogo(
    url: str, uow: UnidadDeTrabajoSql
) -> None:
    motor = crear_motor(url)
    assert set(inspect(motor).get_table_names()) >= TABLAS
    motor.dispose()
    assert uow.catalogo.campos() == list(CATALOGO)


def test_el_catalogo_de_la_bd_alimenta_la_tabla_de_simbolos(uow: UnidadDeTrabajoSql) -> None:
    tabla = TablaSimbolos(uow.catalogo.campos())
    campo = tabla.buscar("HORA_TX")
    assert campo is not None
    assert not campo.dominio.contiene(25)


def test_las_migraciones_se_pueden_revertir(url: str) -> None:
    revertir_migraciones(url)
    motor = crear_motor(url)
    assert not TABLAS & set(inspect(motor).get_table_names())
    motor.dispose()
    aplicar_migraciones(url)  # y volver a aplicar


@pytest.mark.parametrize("campo", CATALOGO, ids=lambda c: c.identificador)
def test_el_dominio_se_guarda_y_se_recupera_igual(campo) -> None:  # type: ignore[no-untyped-def]
    assert dominio_desde_json(dominio_a_json(campo.dominio)) == campo.dominio


def test_crear_base_solo_actua_en_sql_server(tmp_path: Path) -> None:
    crear_base_si_no_existe(f"sqlite:///{tmp_path / 'x.db'}")  # no hace nada ni falla


# ---------------------------------------------------------------- compilaciones
def test_cada_compilacion_queda_registrada_con_sus_diagnosticos(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql
) -> None:
    resultado, compilacion_id = reglas.compilar(E02, ["sql"])
    assert not resultado.exitosa
    guardada = uow.compilaciones.obtener(compilacion_id)
    assert guardada is not None
    assert (guardada.exitosa, guardada.objetivo, guardada.regla_id) == (False, "sql", None)
    assert [(d.codigo, d.linea, d.columna) for d in guardada.diagnosticos] == [("SEM002", 1, 3)]
    assert guardada.diagnosticos[0].mensaje.startswith("PAIS_ORIGEN es un texto")
    assert guardada.tiempo_ms > 0
    assert uow.compilaciones.obtener(9999) is None


# ---------------------------------------------------------------- CRUD de reglas y estados
def test_crear_una_regla_valida_la_deja_compilada(reglas: ServicioReglas) -> None:
    regla = reglas.crear("Monto atipico", REFERENCIA, creado_por="sebastian")
    assert regla.id is not None
    assert regla.estado is EstadoRegla.COMPILADA
    assert (regla.prioridad, regla.accion, regla.version) == (1, "BLOQUEAR", 1)
    assert regla.sql_generado is not None and "v_decision_antifraude" in regla.sql_generado
    assert regla.python_generado is not None and regla.python_generado.startswith("def evaluar")
    assert regla.ast_json is not None and '"nodo": "Programa"' in regla.ast_json
    assert regla.creado_por == "sebastian"
    assert regla.creado_en is not None


def test_crear_una_regla_con_errores_la_deja_en_borrador(reglas: ServicioReglas) -> None:
    regla = reglas.crear("Mal tipada", E02)
    assert regla.estado is EstadoRegla.BORRADOR
    assert regla.sql_generado is None


def test_una_regla_con_error_sintactico_tambien_se_guarda(reglas: ServicioReglas) -> None:
    regla = reglas.crear("Incompleta", "SI MONTO_TX > 5000 ENTONCES")
    assert (regla.estado, regla.prioridad, regla.accion) == (EstadoRegla.BORRADOR, None, None)


def test_el_nombre_es_unico(reglas: ServicioReglas) -> None:
    reglas.crear("R1", REFERENCIA)
    with pytest.raises(ReglaDuplicadaError, match="R1"):
        reglas.crear("R1", INTENTOS)


def test_solo_se_activa_lo_que_compila_sin_errores(reglas: ServicioReglas) -> None:
    mala = reglas.crear("Mala", E02)
    assert mala.id is not None
    with pytest.raises(ReglaNoActivableError, match="última compilación tiene errores"):
        reglas.activar(mala.id)
    buena = reglas.crear("Buena", REFERENCIA)
    assert buena.id is not None
    assert reglas.activar(buena.id).estado is EstadoRegla.ACTIVA


def test_desactivar_es_borrado_logico(reglas: ServicioReglas) -> None:
    regla = reglas.crear("R", REFERENCIA)
    assert regla.id is not None
    reglas.activar(regla.id)
    assert reglas.desactivar(regla.id).estado is EstadoRegla.INACTIVA
    assert reglas.obtener(regla.id).codigo_fuente == REFERENCIA  # sigue existiendo
    assert reglas.listar(EstadoRegla.ACTIVA) == []
    assert [r.nombre for r in reglas.listar()] == ["R"]


def test_editar_crea_una_version_y_obliga_a_reactivar(reglas: ServicioReglas) -> None:
    regla = reglas.crear("R", REFERENCIA)
    assert regla.id is not None
    reglas.activar(regla.id)
    editada = reglas.actualizar(regla.id, codigo_fuente=INTENTOS)
    assert (editada.version, editada.estado, editada.accion) == (
        2,
        EstadoRegla.COMPILADA,
        "REVISAR",
    )
    rota = reglas.actualizar(regla.id, codigo_fuente=E02)
    assert (rota.version, rota.estado) == (3, EstadoRegla.BORRADOR)
    with pytest.raises(ReglaNoActivableError):
        reglas.activar(regla.id)


def test_renombrar_respeta_la_unicidad(reglas: ServicioReglas) -> None:
    a = reglas.crear("A", REFERENCIA)
    reglas.crear("B", INTENTOS)
    assert a.id is not None
    assert reglas.actualizar(a.id, nombre="C").nombre == "C"
    with pytest.raises(ReglaDuplicadaError):
        reglas.actualizar(a.id, nombre="B")


def test_regla_inexistente(reglas: ServicioReglas) -> None:
    with pytest.raises(ReglaNoEncontradaError):
        reglas.obtener(404)
    with pytest.raises(ReglaNoEncontradaError):
        reglas.activar(404)


# ---------------------------------------------------------------- programa activo y vista
def test_sin_reglas_activas_la_vista_permite_todo(reglas: ServicioReglas) -> None:
    assert reglas.sql_vista_activa() == VISTA_SIN_REGLAS
    assert reglas.programa_activo().programa.reglas == []


def test_el_programa_activo_une_las_reglas_y_recuerda_su_origen(reglas: ServicioReglas) -> None:
    ref = reglas.crear("Ref", REFERENCIA)
    intentos = reglas.crear("Intentos", INTENTOS)
    reglas.crear("Inactiva", "SI MONTO_TX > 1 ENTONCES BLOQUEAR")
    assert ref.id is not None and intentos.id is not None
    reglas.activar(ref.id)
    reglas.activar(intentos.id)
    activo = reglas.programa_activo()
    assert [activo.regla_id(r) for r in activo.programa.reglas] == [ref.id, intentos.id]
    assert activo.regla_id(None) is None
    sql = reglas.sql_vista_activa()
    assert sql.count("WHEN") == 2
    assert "reglas activas" in sql.splitlines()[0]


def test_en_sqlite_la_vista_no_se_publica(reglas: ServicioReglas) -> None:
    assert reglas.publicar_vista() is False


# ---------------------------------------------------------------- simulación
def test_simulacion_guarda_transacciones_y_decisiones(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql, sesion: Session
) -> None:
    ref = reglas.crear("Ref", REFERENCIA)
    assert ref.id is not None
    reglas.activar(ref.id)
    resumen = ServicioSimulacion(uow, reglas).simular(1_000, 42)
    assert resumen.n_transacciones == 1_000
    assert resumen.reglas_activas == 1
    assert sum(resumen.decisiones.values()) == 1_000
    assert resumen.decisiones["BLOQUEAR"] > 0
    assert resumen.decisiones["REVISAR"] == 0
    assert resumen.latencia_ms["p50"] <= resumen.latencia_ms["p95"] <= resumen.latencia_ms["max"]
    assert resumen.latencia_ms["p95"] < 1  # RNF1
    fraude = resumen.fraude
    assert fraude["detectado"] + fraude["no_detectado"] == fraude["simulado"]
    assert len(sesion.scalars(select(TransaccionModelo.tx_id)).all()) == 1_000
    bloqueos = sesion.scalars(
        select(DecisionModelo.regla_id).where(DecisionModelo.decision == "BLOQUEAR")
    ).all()
    assert set(bloqueos) == {ref.id}
    permitidas = sesion.scalars(
        select(DecisionModelo.regla_id).where(DecisionModelo.decision == "PERMITIR")
    ).all()
    assert set(permitidas) == {None}


def test_una_nueva_simulacion_reemplaza_el_lote(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql, sesion: Session
) -> None:
    servicio = ServicioSimulacion(uow, reglas)
    primera = servicio.simular(300, 1)
    segunda = servicio.simular(200, 2)
    assert primera.simulacion_id != segunda.simulacion_id
    assert len(sesion.scalars(select(TransaccionModelo.tx_id)).all()) == 200
    assert uow.simulaciones.ultima_simulacion() == segunda.simulacion_id
    assert uow.simulaciones.conteo_decisiones(segunda.simulacion_id) == {"PERMITIR": 200}


@pytest.mark.parametrize("n", [0, 100_001])
def test_simulacion_fuera_de_rango(reglas: ServicioReglas, uow: UnidadDeTrabajoSql, n: int) -> None:
    with pytest.raises(ValueError, match="entre 1 y 100000"):
        ServicioSimulacion(uow, reglas).simular(n)


# ---------------------------------------------------------------- métricas del dashboard
def test_metricas_del_dashboard(reglas: ServicioReglas, uow: UnidadDeTrabajoSql) -> None:
    vacio = ServicioMetricas(uow).dashboard()
    assert vacio.compilaciones == {"total": 0, "exitosas": 0, "con_error": 0}
    assert vacio.simulacion_id is None

    reglas.compilar(REFERENCIA)
    reglas.compilar(E02)
    reglas.compilar("SI MONTO_TX > 50$0 ENTONCES BLOQUEAR")
    reglas.compilar("SI MONTO_TX > 5000 ENTONCES")
    ref = reglas.crear("Ref", REFERENCIA)
    assert ref.id is not None
    reglas.activar(ref.id)
    resumen = ServicioSimulacion(uow, reglas).simular(500)

    m = ServicioMetricas(uow).dashboard()
    assert m.compilaciones == {"total": 5, "exitosas": 2, "con_error": 3}
    assert m.errores_por_fase == {"LEXICO": 1, "SINTACTICO": 1, "SEMANTICO": 1}
    assert m.errores_por_codigo == {"LEX001": 1, "SEM002": 1, "SIN002": 1}
    assert m.simulacion_id == resumen.simulacion_id
    assert m.decisiones == resumen.decisiones
    assert 0 < m.latencia_compilacion_ms["p50"] <= m.latencia_compilacion_ms["p95"]


def test_las_advertencias_no_cuentan_como_errores(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql, sesion: Session
) -> None:
    reglas.compilar("SI MONTO_TX > 100 Y MONTO_TX < 50 ENTONCES BLOQUEAR")
    assert sesion.scalars(select(DiagnosticoModelo.codigo)).all() == ["SEM009"]
    m = ServicioMetricas(uow).dashboard()
    assert m.compilaciones["exitosas"] == 1
    assert m.errores_por_codigo == {}


# ---------------------------------------------------------------- percentiles
@pytest.mark.parametrize(
    ("valores", "p", "esperado"),
    [([], 50, 0.0), ([7.0], 95, 7.0), ([1, 2, 3, 4], 50, 2.5), ([1, 2, 3, 4, 5], 100, 5.0),
     (list(range(1, 101)), 95, 95.05)],
)  # fmt: skip
def test_percentil(valores: list[float], p: float, esperado: float) -> None:
    assert percentil(valores, p) == pytest.approx(esperado)


# ---------------------------------------------------------------- demostración
def test_sembrar_carga_las_reglas_de_demo_y_simula(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql
) -> None:
    resumen = sembrar_demo(reglas, ServicioSimulacion(uow, reglas), n_transacciones=500)
    assert resumen is not None
    assert (resumen.reglas_activas, resumen.n_transacciones) == (len(REGLAS_DEMO), 500)
    assert {r.estado for r in reglas.listar()} == {EstadoRegla.ACTIVA}
    assert {r.nombre for r in reglas.listar()} == {nombre for nombre, _ in REGLAS_DEMO}


def test_sembrar_dos_veces_no_duplica(reglas: ServicioReglas, uow: UnidadDeTrabajoSql) -> None:
    simulacion = ServicioSimulacion(uow, reglas)
    assert sembrar_demo(reglas, simulacion, n_transacciones=100) is not None
    assert sembrar_demo(reglas, simulacion, n_transacciones=100) is None
    assert len(reglas.listar()) == len(REGLAS_DEMO)


def test_sembrar_no_toca_una_base_con_datos(
    reglas: ServicioReglas, uow: UnidadDeTrabajoSql
) -> None:
    reglas.crear("Propia", "SI MONTO_TX > 1 ENTONCES BLOQUEAR")
    assert sembrar_demo(reglas, ServicioSimulacion(uow, reglas), n_transacciones=100) is None
    assert [r.nombre for r in reglas.listar()] == ["Propia"]
