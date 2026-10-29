"""Evaluador del AST, generador de transacciones y ausencia de eval/exec en el código."""

import ast
from pathlib import Path

import pytest

from centinela.domain.tipos import Accion
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones
from centinela.semantic.analyzer import analizar

SRC = Path(__file__).resolve().parents[2] / "src" / "centinela"

TX = {
    "tx_id": 1,
    "monto_tx": 400,
    "promedio_30d": 100,
    "moneda": "PEN",
    "pais_origen": "VE",
    "canal": "WEB",
    "hora_tx": 3,
    "intentos_1h": 2,
    "score_dispositivo": 80,
    "es_tarjeta_nueva": True,
    "es_internacional": True,
}


def _evaluador(codigo: str) -> Evaluador:
    lexico = analizar_lexico(codigo)
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    analizar(programa)
    return Evaluador(programa)


def _decide(condicion: str, **cambios: object) -> str:
    return _evaluador(f"SI {condicion} ENTONCES BLOQUEAR").evaluar({**TX, **cambios})


@pytest.mark.parametrize(
    ("condicion", "esperado"),
    [
        ("MONTO_TX > PROMEDIO_30D * 3", "BLOQUEAR"),
        ("MONTO_TX > PROMEDIO_30D * 4", "PERMITIR"),
        ("MONTO_TX >= PROMEDIO_30D * 4", "BLOQUEAR"),
        ("MONTO_TX < 400", "PERMITIR"),
        ("MONTO_TX <= 400", "BLOQUEAR"),
        ("MONTO_TX == 400", "BLOQUEAR"),
        ("MONTO_TX != 400", "PERMITIR"),
        ("MONTO_TX - 100 * 2 == 200", "BLOQUEAR"),
        ("(MONTO_TX - 100) * 2 == 600", "BLOQUEAR"),
        ("MONTO_TX / 8 == 50", "BLOQUEAR"),
        ("MONTO_TX / 3 > 133", "BLOQUEAR"),  # división real, no entera
        ("PAIS_ORIGEN EN ['VE', 'NG']", "BLOQUEAR"),
        ("PAIS_ORIGEN EN ['PE']", "PERMITIR"),
        ("NO (PAIS_ORIGEN == 'PE')", "BLOQUEAR"),
        ("ES_TARJETA_NUEVA == VERDADERO", "BLOQUEAR"),
        ("ES_TARJETA_NUEVA == FALSO", "PERMITIR"),
        ("MONTO_TX > 1 Y HORA_TX > 5", "PERMITIR"),
        ("MONTO_TX > 1 O HORA_TX > 5", "BLOQUEAR"),
        ("HORA_TX > 5 O MONTO_TX > 1 Y CANAL == 'APP'", "PERMITIR"),
    ],
)
def test_semantica_de_las_condiciones(condicion: str, esperado: str) -> None:
    assert _decide(condicion) == esperado


def test_gana_la_primera_regla_en_orden_de_evaluacion() -> None:
    evaluador = _evaluador(
        "REGLA 'b' PRIORIDAD 2: SI MONTO_TX > 1 ENTONCES PERMITIR\n"
        "REGLA 'a' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES REVISAR\n"
    )
    decision = evaluador.decidir(TX)
    assert decision.accion is Accion.REVISAR
    assert decision.regla is not None
    assert decision.regla.nombre == "a"


def test_sin_regla_que_se_cumpla_se_permite_por_defecto() -> None:
    decision = _evaluador("SI MONTO_TX > 99999 ENTONCES BLOQUEAR").decidir(TX)
    assert decision.accion is Accion.PERMITIR
    assert decision.regla is None


def test_un_campo_fuera_del_catalogo_no_se_compila() -> None:
    lexico = analizar_lexico("SI NO_EXISTE > 1 ENTONCES BLOQUEAR")
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    with pytest.raises(ValueError, match="catálogo"):
        Evaluador(programa)


# ---------------------------------------------------------------- transacciones sintéticas
def test_misma_semilla_mismo_lote() -> None:
    primero, segundo = generar_transacciones(500, 42), generar_transacciones(500, 42)
    assert primero == segundo
    assert primero != generar_transacciones(500, 7)


def test_el_lote_cumple_los_dominios_del_catalogo() -> None:
    from centinela.domain.catalogo import CATALOGO

    for tx in generar_transacciones(2_000, 42):
        for campo in CATALOGO:
            assert campo.dominio.contiene(tx[campo.columna_sql]), (campo.identificador, tx)


def test_la_cantidad_y_los_ids() -> None:
    lote = generar_transacciones(25, 1)
    assert [tx["tx_id"] for tx in lote] == list(range(1, 26))
    assert generar_transacciones(0, 1) == []


# ---------------------------------------------------------------- RNF6: nada de eval/exec en src
def _llamadas_prohibidas(archivo: Path) -> list[str]:
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    return [
        f"{archivo.relative_to(SRC)}:{nodo.lineno} {nodo.func.id}()"
        for nodo in ast.walk(arbol)
        if isinstance(nodo, ast.Call)
        and isinstance(nodo.func, ast.Name)
        and nodo.func.id in {"eval", "exec", "compile", "__import__"}
    ]


def test_el_codigo_de_produccion_no_usa_eval_ni_exec() -> None:
    encontrados = [x for a in sorted(SRC.rglob("*.py")) for x in _llamadas_prohibidas(a)]
    assert encontrados == []
