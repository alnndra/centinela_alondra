"""Orquestador de la compilación: léxico → sintáctico → AST → semántico → traducción.

Si hay errores léxicos o sintácticos no se ejecuta el semántico ni la traducción (§5.3); se
informan todos los errores LEX y SIN de una vez. Las advertencias no impiden traducir.
"""

from collections.abc import Callable, Sequence
from time import perf_counter

from centinela.backend import OBJETIVOS, traductor_para
from centinela.backend.base import ORIGEN_POR_DEFECTO
from centinela.domain.ast import Programa
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import CompilationResult, NodoArbol
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.semantic.analyzer import analizar
from centinela.semantic.symbol_table import TablaSimbolos

FASES = ("lexico", "sintactico", "ast", "semantico", "traduccion")

# La derivación BNF la dibuja infraestructura (visualization); se inyecta para no invertir capas.
GeneradorDerivacion = Callable[[NodoArbol], list[str]]


class Compilador:
    def __init__(
        self,
        tabla: TablaSimbolos | None = None,
        derivacion: GeneradorDerivacion | None = None,
    ) -> None:
        self._tabla = tabla or TablaSimbolos()
        self._derivacion = derivacion

    def compilar(
        self,
        codigo: str,
        objetivos: Sequence[str] = OBJETIVOS,
        origen: str = ORIGEN_POR_DEFECTO,
    ) -> CompilationResult:
        traductores = [traductor_para(o) for o in objetivos]  # falla pronto si hay uno inválido
        inicio = perf_counter()
        resultado = CompilationResult(codigo_fuente=codigo)
        tiempos = dict.fromkeys((*FASES, "total"), 0.0)

        lexico = _medir(tiempos, "lexico", analizar_lexico, codigo)
        sintactico = _medir(tiempos, "sintactico", analizar_sintaxis, lexico.flujo)
        resultado.tokens = lexico.tokens
        resultado.arbol_sintactico = sintactico.arbol
        diagnosticos = [*lexico.diagnosticos, *sintactico.diagnosticos]

        if sintactico.arbol is not None and self._derivacion is not None:
            resultado.derivacion = _medir(tiempos, "sintactico", self._derivacion, sintactico.arbol)

        if not diagnosticos and sintactico.arbol is not None:
            programa = _medir(tiempos, "ast", construir_ast, sintactico.contexto)
            semantico = _medir(tiempos, "semantico", analizar, programa, self._tabla)
            resultado.ast = programa
            resultado.tabla_simbolos = self._tabla.todos()
            diagnosticos += semantico.diagnosticos
            if not _hay_errores(diagnosticos):
                traducciones = {}
                with _Cronometro(tiempos, "traduccion"):
                    for traductor in traductores:
                        traducciones[traductor.nombre] = _traducir(traductor, programa, origen)
                resultado.traducciones = traducciones

        resultado.diagnosticos = sorted(diagnosticos, key=lambda d: (d.linea, d.columna, d.codigo))
        resultado.exitosa = not _hay_errores(diagnosticos)
        tiempos["total"] = (perf_counter() - inicio) * 1000
        resultado.tiempos_ms = tiempos
        return resultado


def _hay_errores(diagnosticos: Sequence[Diagnostico]) -> bool:
    return any(d.es_error for d in diagnosticos)


def _traducir(traductor, programa: Programa, origen: str) -> str:  # type: ignore[no-untyped-def]
    texto: str = traductor.traducir(programa, origen)
    return texto


def _medir[**P, R](
    tiempos: dict[str, float], fase: str, funcion: Callable[P, R], *args: P.args, **kw: P.kwargs
) -> R:
    """Ejecuta ``funcion`` y suma su duración (ms) a ``fase``."""
    with _Cronometro(tiempos, fase):
        return funcion(*args, **kw)


class _Cronometro:
    def __init__(self, tiempos: dict[str, float], fase: str) -> None:
        self._tiempos, self._fase = tiempos, fase

    def __enter__(self) -> None:
        self._inicio = perf_counter()

    def __exit__(self, *_: object) -> None:
        self._tiempos[self._fase] += (perf_counter() - self._inicio) * 1000
