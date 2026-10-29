"""Indicadores de Resultados del TF (OE1–OE5) → reports/metricas.json.

Todo se mide al ejecutar: el corpus se compila, el parser se regenera con ANTLR para contar
conflictos, los tiempos se cronometran, el T-SQL y el Python generados se ejecutan sobre
10 000 transacciones y la línea base se corre en SQL Server (tests/baseline/linea_base.py).

Uso: python scripts/metricas.py [--sin-sqlserver]
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Any

from sqlalchemy import text

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tests" / "baseline"))

from centinela.domain.resultado import CompilationResult  # noqa: E402
from centinela.infrastructure.composicion import crear_compilador  # noqa: E402
from centinela.pipeline.servicios.estadistica import percentil  # noqa: E402
from centinela.runtime.evaluator import Evaluador  # noqa: E402
from centinela.runtime.transacciones import generar_transacciones  # noqa: E402

CORPUS = RAIZ / "tests" / "corpus"
GENERADO = RAIZ / "src" / "centinela" / "frontend" / "generated"
GRAMATICA = RAIZ / "grammar"
SALIDA = RAIZ / "reports" / "metricas.json"
REPETICIONES = 20
N_TRANSACCIONES = 10_000
FASE = {"lexicas": "LEXICO", "sintacticas": "SINTACTICO", "semanticas": "SEMANTICO"}
NO_TOKENS = {"COMENTARIO", "ESPACIO", "ERROR_LEXICO"}  # se descartan o son el error léxico


def _fraccion(ok: int, total: int) -> dict[str, Any]:
    return {"ok": ok, "total": total, "pct": round(100 * ok / total, 2) if total else None}


def _ms(valores: list[float]) -> dict[str, float]:
    return {"p50": round(percentil(valores, 50), 3), "p95": round(percentil(valores, 95), 3)}


# ---------------------------------------------------------------- corpus
def compilar_corpus() -> dict[str, list[tuple[str, str, CompilationResult]]]:
    compilador = crear_compilador()
    grupos: dict[str, list[tuple[str, str, CompilationResult]]] = {"VALIDAS": []}
    for archivo in sorted((CORPUS / "validas").glob("*.cnl")):
        grupos["VALIDAS"].append(
            (archivo.stem, "", compilador.compilar(archivo.read_text(encoding="utf-8")))
        )
    for carpeta, fase in FASE.items():
        grupos[fase] = []
        for archivo in sorted((CORPUS / "invalidas" / carpeta).glob("*.cnl")):
            codigo = archivo.read_text(encoding="utf-8")
            esperado = re.match(r"# ESPERA: (\w+)", codigo)
            assert esperado, archivo
            grupos[fase].append((archivo.stem, esperado.group(1), compilador.compilar(codigo)))
    return grupos


def _detectado(esperado: str, r: CompilationResult) -> bool:
    return not r.exitosa and bool(r.diagnosticos) and r.diagnosticos[0].codigo == esperado


# ---------------------------------------------------------------- ANTLR
def categorias_lexicas() -> dict[str, Any]:
    lexer = (GRAMATICA / "AntifraudeLexer.g4").read_text(encoding="utf-8")
    reglas = re.findall(r"^([A-Z_][A-Z0-9_]*)\s*:", lexer, re.M)
    tokens = [r for r in reglas if r not in NO_TOKENS]
    return {"con_expresion_regular": len(tokens), "total": 24, "tokens": tokens}


def regenerar_parser() -> dict[str, Any]:
    """Genera de nuevo con -Werror y compara con el código versionado (RNF3)."""
    antlr = RAIZ / ".venv" / ("Scripts/antlr4.exe" if os.name == "nt" else "bin/antlr4")
    with tempfile.TemporaryDirectory() as tmp:
        proceso = subprocess.run(
            [str(antlr), "-v", "4.13.2", "-Dlanguage=Python3", "-visitor", "-no-listener",
             "-Werror", "-Xexact-output-dir", "-o", tmp,
             "AntifraudeLexer.g4", "AntifraudeParser.g4"],
            cwd=GRAMATICA, capture_output=True, text=True,
        )  # fmt: skip
        avisos = [
            linea for linea in (proceso.stdout + proceso.stderr).splitlines() if linea.strip()
        ]
        normalizar = lambda s: re.sub(r"^# Generated from .*$", "", s, flags=re.M)  # noqa: E731
        nuevos = {p.name: normalizar(p.read_text(encoding="utf-8")) for p in Path(tmp).glob("*.py")}
    versionados = {
        p.name: normalizar(p.read_text(encoding="utf-8")) for p in GENERADO.glob("Antifraude*.py")
    }
    iguales = sum(1 for n, c in versionados.items() if nuevos.get(n) == c)
    return {
        "codigo_salida": proceso.returncode,
        "conflictos_o_avisos": len(avisos),
        "detalle": avisos[:10],
        "archivos_generados": _fraccion(iguales, len(versionados)),
    }


# ---------------------------------------------------------------- tiempos
def tiempos(validas: list[tuple[str, str, CompilationResult]]) -> dict[str, Any]:
    compilador = crear_compilador()
    fuentes = [r.codigo_fuente for _, _, r in validas]
    for codigo in fuentes:  # calentamiento de la caché DFA de ANTLR
        compilador.compilar(codigo)
    lex_sin, total, pared = [], [], []
    for _ in range(REPETICIONES):
        for codigo in fuentes:
            inicio = perf_counter()
            r = compilador.compilar(codigo)
            pared.append((perf_counter() - inicio) * 1000)
            lex_sin.append(r.tiempos_ms["lexico"] + r.tiempos_ms["sintactico"])
            total.append(r.tiempos_ms["total"])
    return {
        "compilaciones": len(pared),
        "lexico_sintactico_ms": _ms(lex_sin),
        "compilacion_ms": _ms(pared),
    }


# ---------------------------------------------------------------- equivalencia y simulación
def programa_valido(validas: list[tuple[str, str, CompilationResult]]) -> CompilationResult:
    """Las 30 reglas válidas juntas, como un programa de reglas activas."""
    codigo = "\n".join(r.codigo_fuente for _, _, r in validas)
    resultado = crear_compilador().compilar(codigo)
    assert resultado.exitosa, [d.formato() for d in resultado.errores]
    return resultado


def evaluacion(programa: CompilationResult) -> dict[str, Any]:
    assert programa.ast is not None
    evaluador = Evaluador(programa.ast)
    espacio: dict[str, Any] = {}
    exec(programa.traducciones["python"], espacio)  # artefacto generado: solo para medirlo
    python = espacio["evaluar"]
    lote = generar_transacciones(N_TRANSACCIONES, 42)
    latencias, decisiones, coincide_python = [], {"BLOQUEAR": 0, "REVISAR": 0, "PERMITIR": 0}, 0
    for tx in lote:
        inicio = perf_counter()
        decision = evaluador.decidir(tx).accion.value
        latencias.append((perf_counter() - inicio) * 1000)
        decisiones[decision] += 1
        coincide_python += python(tx) == decision
    return {
        "reglas": len(programa.ast.reglas),
        "transacciones": len(lote),
        "decisiones": decisiones,
        "evaluacion_por_tx_ms": {k: round(v * 1000, 2) for k, v in _ms(latencias).items()}
        | {"unidad": "µs"},
        "evaluador_vs_python": _fraccion(coincide_python, len(lote)),
    }


def equivalencia_sql(programa: CompilationResult) -> dict[str, Any]:
    """La vista T-SQL generada, ejecutada en SQL Server, frente al Python generado."""
    import linea_base  # tests/baseline: reutiliza la base de pruebas y su lote

    assert programa.ast is not None
    motor = linea_base.preparar_base()
    try:
        with motor.connect() as conexion:
            conexion.execute(
                text(programa.traducciones["sql"]).execution_options(no_parameters=True)
            )
            conexion.commit()
            filas = conexion.execute(
                text("SELECT tx_id, decision FROM dsl.v_decision_antifraude")
            ).all()
    finally:
        motor.dispose()
    espacio: dict[str, Any] = {}
    exec(programa.traducciones["python"], espacio)
    lote = {tx["tx_id"]: tx for tx in generar_transacciones(N_TRANSACCIONES, 42)}
    iguales = sum(1 for tx_id, d in filas if espacio["evaluar"](lote[int(tx_id)]) == d)
    return _fraccion(iguales, len(lote))


def sonarqube() -> dict[str, Any] | None:
    ruta = RAIZ / "reports" / "sonar.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


# ---------------------------------------------------------------- informe
def medir(con_sqlserver: bool) -> dict[str, Any]:
    g = compilar_corpus()
    validas, lex, sin, sem = g["VALIDAS"], g["LEXICO"], g["SINTACTICO"], g["SEMANTICO"]
    invalidas = lex + sin + sem
    antlr = regenerar_parser()
    programa = programa_valido(validas)
    linea = None
    if con_sqlserver:
        import linea_base

        linea = linea_base.ejecutar()
    tokens_ok = sum(
        1 for _, _, r in validas
        if not any(d.fase.value == "LEXICO" for d in r.diagnosticos)
        and all(t.token != "ERROR_LEXICO" for t in r.tokens)
    )  # fmt: skip
    return {
        "generado_en": datetime.now(UTC).isoformat(timespec="seconds"),
        "corpus": {"validas": len(validas), "invalidas": {f: len(g[f]) for f in FASE.values()}},
        "oe1": {
            "categorias_lexicas": categorias_lexicas(),
            "automatas_modelados": 8,
            "tokens_correctos_en_validas": _fraccion(tokens_ok, len(validas)),
            "errores_lex_detectados": _fraccion(sum(_detectado(e, r) for _, e, r in lex), len(lex)),
        },
        "oe2": {
            "validas_derivadas_sin_error": _fraccion(
                sum(1 for _, _, r in validas if r.derivacion and r.arbol_sintactico), len(validas)
            ),
            "antlr": antlr,
            "errores_sin_detectados": _fraccion(sum(_detectado(e, r) for _, e, r in sin), len(sin)),
        },
        "oe3": {**tiempos(validas), "codigo_generado_desde_g4": antlr["archivos_generados"]},
        "oe4": {
            "errores_sem_detectados": _fraccion(sum(_detectado(e, r) for _, e, r in sem), len(sem)),
            "falsos_positivos_en_validas": sum(1 for _, _, r in validas if r.diagnosticos),
            "falsos_negativos_semanticos": sum(1 for _, _, r in sem if r.exitosa),
        },
        "oe5": {
            "invalidas_rechazadas": _fraccion(
                sum(1 for _, _, r in invalidas if not r.exitosa), len(invalidas)
            ),
            "validas_aceptadas": _fraccion(
                sum(1 for _, _, r in validas if r.exitosa), len(validas)
            ),
            "coincidencia_tsql_vs_python": equivalencia_sql(programa) if con_sqlserver else None,
            "linea_base": None if linea is None else {k: v for k, v in linea.items()},
            "sonarqube": sonarqube(),
        },
        "simulacion": evaluacion(programa),
        "comprensibilidad_diagnosticos": {
            "valor": None,
            "nota": "requiere una encuesta a analistas no programadores (escala de 1 a 5)",
        },
    }


def resumen(m: dict[str, Any]) -> list[str]:
    o1, o2, o3, o4, o5, s = m["oe1"], m["oe2"], m["oe3"], m["oe4"], m["oe5"], m["simulacion"]
    f = lambda x: f"{x['ok']}/{x['total']}"  # noqa: E731
    ms = lambda x: f"{x['p50']} / {x['p95']} ms"  # noqa: E731
    filas = [
        (
            "OE1 categorías léxicas con ER",
            f"{o1['categorias_lexicas']['con_expresion_regular']}/24",
        ),
        ("OE1 tokens correctos en válidas", f"{o1['tokens_correctos_en_validas']['pct']} %"),
        ("OE1 errores LEX detectados", f(o1["errores_lex_detectados"])),
        ("OE2 válidas derivadas sin error", f(o2["validas_derivadas_sin_error"])),
        ("OE2 conflictos/avisos de ANTLR", str(o2["antlr"]["conflictos_o_avisos"])),
        ("OE2 errores SIN detectados", f(o2["errores_sin_detectados"])),
        ("OE3 léxico+sintáctico p50 / p95", ms(o3["lexico_sintactico_ms"])),
        ("OE3 compilación completa p50 / p95", ms(o3["compilacion_ms"])),
        ("OE3 código generado desde .g4", f"{o3['codigo_generado_desde_g4']['pct']} %"),
        ("OE4 errores SEM detectados", f(o4["errores_sem_detectados"])),
        (
            "OE4 falsos positivos / negativos",
            f"{o4['falsos_positivos_en_validas']} / {o4['falsos_negativos_semanticos']}",
        ),
        ("OE5 inválidas rechazadas", f(o5["invalidas_rechazadas"])),
        ("OE5 válidas aceptadas", f(o5["validas_aceptadas"])),
    ]
    if o5["coincidencia_tsql_vs_python"]:
        filas.append(
            ("OE5 T-SQL ≡ Python (10 000 tx)", f"{o5['coincidencia_tsql_vs_python']['pct']} %")
        )
    if o5["linea_base"]:
        lb = o5["linea_base"]
        filas.append(
            (
                "OE5 línea base (T-SQL a mano)",
                f"fallan o deciden mal {lb['fallas_o_decisiones_incorrectas']}/30; "
                f"llegan a ejecución {lb['defectuosas_que_llegan_a_ejecucion']} → CENTINELA "
                f"{lb['centinela_defectuosas_que_llegan_a_ejecucion']}",
            )
        )
    if o5["sonarqube"]:
        filas.append(("OE5 SonarQube", str(o5["sonarqube"]["quality_gate"])))
    d = s["decisiones"]
    filas.append(
        (
            f"Simulación ({s['reglas']} reglas)",
            f"BLOQUEAR {d['BLOQUEAR']}, REVISAR {d['REVISAR']}, PERMITIR {d['PERMITIR']}; "
            f"evaluar p95 {s['evaluacion_por_tx_ms']['p95']} µs",
        )
    )
    return [f"{etiqueta:<37}{valor}" for etiqueta, valor in filas]


def main() -> None:
    metricas = medir(con_sqlserver="--sin-sqlserver" not in sys.argv)
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(metricas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n".join(resumen(metricas)))
    print(f"\n→ {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
