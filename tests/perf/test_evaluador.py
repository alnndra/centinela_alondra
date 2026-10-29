"""Rendimiento del evaluador: ≤ 1 ms por transacción (RNF1)."""

import pytest

from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones

LIMITE_S = 0.001

REGLAS = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
    "REGLA 'Intentos' PRIORIDAD 2: SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR\n"
    "SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR\n"
)


@pytest.fixture(scope="module")
def evaluador() -> Evaluador:
    lexico = analizar_lexico(REGLAS)
    return Evaluador(construir_ast(analizar_sintaxis(lexico.flujo).contexto))


@pytest.mark.perf
def test_evaluar_una_transaccion_toma_menos_de_1_ms(benchmark, evaluador: Evaluador) -> None:  # type: ignore[no-untyped-def]
    tx = generar_transacciones(1, 42)[0]
    benchmark(evaluador.evaluar, tx)
    # media y no máximo: un pico aislado del sistema operativo no es el costo de evaluar
    assert benchmark.stats["mean"] < LIMITE_S
    assert benchmark.stats["median"] < LIMITE_S / 100  # holgura real: microsegundos


@pytest.mark.perf
def test_un_lote_de_10000_transacciones_promedia_menos_de_1_ms(
    benchmark, evaluador: Evaluador
) -> None:  # type: ignore[no-untyped-def]
    lote = generar_transacciones(10_000, 42)
    benchmark.pedantic(lambda: [evaluador.evaluar(tx) for tx in lote], rounds=3, iterations=1)
    assert benchmark.stats["mean"] / len(lote) < LIMITE_S
