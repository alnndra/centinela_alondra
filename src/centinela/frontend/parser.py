"""Análisis sintáctico: parse tree de ANTLR, árbol serializable y diagnósticos SIN."""

from dataclasses import dataclass

from antlr4 import CommonTokenStream, Token
from antlr4.tree.Tree import TerminalNode

from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import NodoArbol
from centinela.frontend.error_listener import EscuchaSintactica
from centinela.frontend.generated.AntifraudeParser import AntifraudeParser

# Reglas de AntifraudeParser.g4 -> no terminales de G = (V, T, P, S)
NO_TERMINALES = {
    "programa": "PROGRAMA",
    "regla": "REGLA",
    "cabecera": "CABECERA",
    "condicion": "CONDICION",
    "terminoLogico": "TERMINO_LOGICO",
    "factorLogico": "FACTOR_LOGICO",
    "comparacion": "COMPARACION",
    "lista": "LISTA",
    "exprArit": "EXPR_ARIT",
    "termino": "TERMINO",
    "factor": "FACTOR",
    "valor": "VALOR",
    "accion": "ACCION",
}


@dataclass
class ResultadoSintactico:
    contexto: AntifraudeParser.ProgramaContext  # parse tree que consume ast_builder
    arbol: NodoArbol | None  # None si hubo algún error (léxico o sintáctico)
    diagnosticos: list[Diagnostico]


def a_nodo_arbol(nodo: object, nombres_regla: list[str]) -> NodoArbol | None:
    """Convierte el parse tree al árbol serializable; omite EOF (PROGRAMA ⇒ REGLA)."""
    if isinstance(nodo, TerminalNode):
        if nodo.symbol.type == Token.EOF:
            return None
        return NodoArbol(AntifraudeParser.symbolicNames[nodo.symbol.type], nodo.getText())
    nombre = NO_TERMINALES[nombres_regla[nodo.getRuleIndex()]]  # type: ignore[attr-defined]
    hijos = [a_nodo_arbol(h, nombres_regla) for h in nodo.getChildren()]  # type: ignore[attr-defined]
    return NodoArbol(nombre, hijos=[h for h in hijos if h is not None])


def analizar_sintaxis(flujo: CommonTokenStream) -> ResultadoSintactico:
    parser = AntifraudeParser(flujo)
    parser.removeErrorListeners()
    escucha = EscuchaSintactica()
    parser.addErrorListener(escucha)
    contexto = parser.programa()  # type: ignore[no-untyped-call]  # código generado sin tipos
    arbol = None if escucha.hubo_errores else a_nodo_arbol(contexto, parser.ruleNames)
    return ResultadoSintactico(contexto, arbol, escucha.diagnosticos)
