"""Traduce los errores de ANTLR a diagnósticos de negocio (§6).

Clasificación a partir de los tokens que el parser esperaba en el punto del error:
  * se esperaba ``)`` o ``]``            -> SIN003 (falta cerrar)
  * se esperaba una acción               -> SIN002 (falta BLOQUEAR/PERMITIR/REVISAR)
  * se esperaba SI o REGLA               -> SIN001, variante "inicio"
  * cualquier otro caso                  -> SIN001
El mensaje crudo de ANTLR nunca se muestra al analista: va a ``detalle_tecnico``.
"""

from typing import Any

from antlr4 import Token
from antlr4.error.ErrorListener import ErrorListener

from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.frontend.generated.AntifraudeParser import AntifraudeParser as P

_ACCIONES = frozenset({P.BLOQUEAR, P.PERMITIR, P.REVISAR})
_INICIO = frozenset({P.PR_REGLA, P.SI})
_MAX_ESPERADOS = 6

# apertura -> (cierre, nombre del delimitador)
_DELIMITADORES = {P.PAR_IZQ: (P.PAR_DER, "paréntesis"), P.COR_IZQ: (P.COR_DER, "corchete")}

# Nombre para el analista de cada token; el orden del diccionario es el orden en que se listan.
_AMIGABLES = {
    P.IDENTIFICADOR: "un campo",
    P.NUMERO: "un número",
    P.CADENA: "un texto entre comillas",
    P.BOOLEANO: "un valor lógico (VERDADERO o FALSO)",
    P.PAR_IZQ: "'('",
    P.OP_RELACIONAL: "un operador de comparación",
    P.OP_SUMA: "'+' o '-'",
    P.OP_MULT: "'*' o '/'",
    P.EN: "EN",
    P.OP_NOT: "NO",
    P.OP_AND: "Y",
    P.OP_OR: "O",
    P.SI: "SI",
    P.ENTONCES: "ENTONCES",
    P.PR_REGLA: "REGLA",
    P.PRIORIDAD: "PRIORIDAD",
    P.BLOQUEAR: "BLOQUEAR",
    P.PERMITIR: "PERMITIR",
    P.REVISAR: "REVISAR",
    P.PAR_DER: "')'",
    P.COR_IZQ: "'['",
    P.COR_DER: "']'",
    P.COMA: "','",
    P.DOS_PUNTOS: "':'",
}
_ORDEN = {tipo: i for i, tipo in enumerate(_AMIGABLES)}


def describir_esperados(esperados: frozenset[int]) -> str:
    ordenados = sorted(esperados, key=lambda t: _ORDEN.get(t, len(_ORDEN)))
    nombres = list(dict.fromkeys(_AMIGABLES.get(t, P.symbolicNames[t]) for t in ordenados))
    if not nombres:
        return "otro símbolo"
    if len(nombres) > _MAX_ESPERADOS:
        return ", ".join(nombres[:_MAX_ESPERADOS]) + " u otro símbolo válido"
    if len(nombres) == 1:
        return nombres[0]
    return ", ".join(nombres[:-1]) + " o " + nombres[-1]


def _aperturas_sin_cerrar(tokens: list[Token], hasta: int) -> list[tuple[int, int]]:
    """Pila de (tipo de apertura, columna) de los ( y [ aún abiertos antes de ``hasta``."""
    pila: list[tuple[int, int]] = []
    cierre_a_apertura = {cierre: apertura for apertura, (cierre, _) in _DELIMITADORES.items()}
    for token in tokens[:hasta]:
        if token.type in _DELIMITADORES:
            pila.append((token.type, token.column))
        elif token.type in cierre_a_apertura:
            for i in range(len(pila) - 1, -1, -1):
                if pila[i][0] == cierre_a_apertura[token.type]:
                    del pila[i]
                    break
    return pila


def _encontrado(simbolo: Token) -> str:
    return "el final del texto" if simbolo.type == Token.EOF else f"'{simbolo.text}'"


def clasificar(
    simbolo: Token,
    esperados: frozenset[int],
    linea: int,
    columna: int,
    tokens: list[Token],
    detalle_tecnico: str,
) -> Diagnostico:
    for apertura, col_apertura in reversed(_aperturas_sin_cerrar(tokens, simbolo.tokenIndex)):
        cierre, nombre = _DELIMITADORES[apertura]
        if cierre in esperados:
            return crear(
                "SIN003", linea, columna,
                delimitador=nombre, columna_apertura=col_apertura,
                detalle_tecnico=detalle_tecnico,
            )  # fmt: skip
    if esperados and esperados <= _ACCIONES:
        return crear("SIN002", linea, columna, detalle_tecnico=detalle_tecnico)
    if esperados == _INICIO:
        return crear("SIN001", linea, columna, variante="inicio", detalle_tecnico=detalle_tecnico)
    return crear(
        "SIN001", linea, columna,
        encontrado=_encontrado(simbolo), esperado=describir_esperados(esperados),
        detalle_tecnico=detalle_tecnico,
    )  # fmt: skip


class EscuchaSintactica(ErrorListener):  # type: ignore[misc]
    """Recolecta todos los errores sintácticos de una compilación (recuperación de ANTLR)."""

    def __init__(self) -> None:
        super().__init__()
        self.diagnosticos: list[Diagnostico] = []
        self.hubo_errores = False  # incluye los que ya cubre el análisis léxico

    # ANTLR invoca este método con argumentos posicionales: los nombres son libres.
    def syntaxError(  # noqa: N802
        self,
        parser: Any,
        simbolo: Any,
        linea: int,
        columna: int,
        mensaje: str,
        excepcion: Any,
    ) -> None:
        self.hubo_errores = True
        if simbolo.type == P.ERROR_LEXICO:
            return  # ya informado como LEX001/LEX002; no se duplica como error sintáctico
        esperados = frozenset(t for t in parser.getExpectedTokens() if t > 0)
        tokens = parser.getTokenStream().tokens
        self.diagnosticos.append(clasificar(simbolo, esperados, linea, columna, tokens, mensaje))
