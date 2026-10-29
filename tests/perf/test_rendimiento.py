"""RNF1 sobre el corpus: compilar una regla ≤ 10 ms (p95) y evaluar una transacción ≤ 1 ms (p95)."""

from dataclasses import replace
from pathlib import Path
from time import perf_counter

import pytest

from centinela.infrastructure.composicion import crear_compilador
from centinela.pipeline.servicios.estadistica import percentil
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones

VALIDAS = sorted((Path(__file__).resolve().parents[1] / "corpus" / "validas").glob("*.cnl"))
REPETICIONES = 20
LIMITE_COMPILAR_MS = 10.0
LIMITE_EVALUAR_MS = 1.0


@pytest.mark.perf
def test_compilar_una_regla_del_corpus_toma_menos_de_10_ms_en_p95() -> None:
    compilador = crear_compilador()  # el mismo que usa la API (incluye la derivación)
    fuentes = [a.read_text(encoding="utf-8") for a in VALIDAS]
    for codigo in fuentes:  # calentamiento: la primera pasada llena la caché DFA de ANTLR
        compilador.compilar(codigo)
    tiempos = []
    for _ in range(REPETICIONES):
        for codigo in fuentes:
            inicio = perf_counter()
            compilador.compilar(codigo)
            tiempos.append((perf_counter() - inicio) * 1000)
    p95 = percentil(tiempos, 95)
    assert p95 <= LIMITE_COMPILAR_MS, f"p95 = {p95:.2f} ms"


@pytest.mark.perf
def test_evaluar_con_las_30_reglas_validas_activas_toma_menos_de_1_ms_en_p95() -> None:
    compilador = crear_compilador()
    programas = [compilador.compilar(a.read_text(encoding="utf-8")).ast for a in VALIDAS]
    reglas = [r for p in programas if p is not None for r in p.reglas]
    assert programas[0] is not None
    evaluador = Evaluador(replace(programas[0], reglas=reglas))
    tiempos = []
    for tx in generar_transacciones(10_000, 42):
        inicio = perf_counter()
        evaluador.evaluar(tx)
        tiempos.append((perf_counter() - inicio) * 1000)
    p95 = percentil(tiempos, 95)
    assert p95 <= LIMITE_EVALUAR_MS, f"p95 = {p95:.4f} ms con {len(reglas)} reglas"
