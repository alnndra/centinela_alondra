"""Equivalencia: evaluador ≡ Python generado en 10 000 transacciones (semilla 42), §14."""

from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from centinela.backend.python_gen import TraductorPython
from centinela.domain.ast import Programa
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones
from centinela.semantic.analyzer import analizar

N = 10_000
SEMILLA = 42
CORPUS = Path(__file__).resolve().parents[1] / "corpus" / "validas"

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)

PROGRAMAS = {
    "referencia": REFERENCIA,
    "v1_umbral_exacto": "SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR",
    "prioridades_y_severidad": (
        "REGLA 'permite_qr' PRIORIDAD 2: SI CANAL == 'QR' Y MONTO_TX < 200 ENTONCES PERMITIR\n"
        "REGLA 'bloquea_alto' PRIORIDAD 1:\n"
        "SI MONTO_TX >= 5000 O INTENTOS_1H >= 6 ENTONCES BLOQUEAR\n"
        "REGLA 'revisa_noche' PRIORIDAD 2:\n"
        "SI HORA_TX < 5 Y SCORE_DISPOSITIVO <= 30 ENTONCES REVISAR\n"
        "SI ES_TARJETA_NUEVA == VERDADERO Y MONTO_TX > 1500 ENTONCES REVISAR\n"
    ),
    "negacion_y_agrupacion": (
        "SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR\n"
        "SI NO (CANAL EN ['WEB', 'APP'] O HORA_TX != 12) ENTONCES REVISAR\n"
    ),
    "aritmetica": (
        "SI (MONTO_TX - PROMEDIO_30D) * 2 > PROMEDIO_30D + 100 ENTONCES REVISAR\n"
        "SI MONTO_TX - (PROMEDIO_30D - 50) > 4000 ENTONCES BLOQUEAR\n"
        "SI MONTO_TX / 2 >= 2500 ENTONCES REVISAR\n"
    ),
    "booleanos_y_listas": (
        "SI ES_INTERNACIONAL == VERDADERO Y PAIS_ORIGEN EN ['VE'] ENTONCES BLOQUEAR\n"
        "SI ES_TARJETA_NUEVA != FALSO Y CANAL EN ['POS', 'QR'] ENTONCES REVISAR\n"
        "SI INTENTOS_1H EN [3, 4, 5] ENTONCES REVISAR\n"
    ),
    "ninguna_regla_aplica": "SI MONTO_TX > 999999 ENTONCES BLOQUEAR",
}


def _programa(codigo: str) -> Programa:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert lexico.diagnosticos == [] and sintactico.diagnosticos == [], codigo
    programa = construir_ast(sintactico.contexto)
    assert [d for d in analizar(programa).diagnosticos if d.es_error] == [], codigo
    return programa


def _funcion_generada(programa: Programa) -> Callable[[dict[str, Any]], str]:
    codigo = TraductorPython().traducir(programa)
    espacio: dict[str, Any] = {}
    exec(compile(codigo, "<generado>", "exec"), espacio)  # solo en pruebas
    funcion: Callable[[dict[str, Any]], str] = espacio["evaluar"]
    return funcion


@pytest.fixture(scope="module")
def transacciones() -> list[dict[str, Any]]:
    return generar_transacciones(N, SEMILLA)


@pytest.mark.parametrize("nombre", PROGRAMAS)
def test_evaluador_equivale_al_python_generado_en_el_100_por_ciento(
    nombre: str, transacciones: list[dict[str, Any]]
) -> None:
    programa = _programa(PROGRAMAS[nombre])
    evaluador = Evaluador(programa)
    generada = _funcion_generada(programa)
    distintas = [tx["tx_id"] for tx in transacciones if evaluador.evaluar(tx) != generada(tx)]
    assert distintas == []


def test_la_comparacion_es_significativa_hay_de_todas_las_decisiones(
    transacciones: list[dict[str, Any]],
) -> None:
    evaluador = Evaluador(_programa(PROGRAMAS["prioridades_y_severidad"]))
    decisiones = Counter(evaluador.evaluar(tx) for tx in transacciones)
    assert set(decisiones) == {"BLOQUEAR", "REVISAR", "PERMITIR"}
    assert all(cantidad > 50 for cantidad in decisiones.values())


def test_la_regla_de_referencia_bloquea_y_permite(transacciones: list[dict[str, Any]]) -> None:
    evaluador = Evaluador(_programa(REFERENCIA))
    decisiones = Counter(evaluador.evaluar(tx) for tx in transacciones)
    assert decisiones["BLOQUEAR"] > 0
    assert decisiones["PERMITIR"] > decisiones["BLOQUEAR"]


@pytest.mark.parametrize("archivo", sorted(CORPUS.glob("*.cnl")), ids=lambda p: p.stem)
def test_equivalencia_en_el_corpus_valido(
    archivo: Path, transacciones: list[dict[str, Any]]
) -> None:
    programa = _programa(archivo.read_text(encoding="utf-8"))
    evaluador = Evaluador(programa)
    generada = _funcion_generada(programa)
    assert all(evaluador.evaluar(tx) == generada(tx) for tx in transacciones)


def test_los_bordes_estan_presentes_en_los_datos(transacciones: list[dict[str, Any]]) -> None:
    exactos = sum(1 for tx in transacciones if tx["monto_tx"] == tx["promedio_30d"] * 3)
    en_umbral = sum(1 for tx in transacciones if tx["monto_tx"] in (1500, 5000))
    assert exactos > 50
    assert en_umbral > 50
