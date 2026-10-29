"""Contrato de las reglas semánticas (patrón Strategy) y utilidades de redacción."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol

from centinela.domain.ast import Identificador, Literal, Nodo, Programa, recorrer
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.tipos import TipoDato
from centinela.semantic.symbol_table import TablaSimbolos


@dataclass(frozen=True)
class ContextoSemantico:
    """Entrada de cada regla: el AST ya anotado por el verificador de tipos."""

    programa: Programa
    tabla: TablaSimbolos


class Check(Protocol):
    """Una regla SEM. Devuelve todos los diagnósticos de su código en el programa."""

    codigo: str

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]: ...


def nodos_de[N: Nodo](programa: Programa, clase: type[N]) -> Iterator[N]:
    return (n for n in recorrer(programa) if isinstance(n, clase))


_NOMBRE_TIPO = {
    TipoDato.NUMERICO: "un número",
    TipoDato.CADENA: "un texto",
    TipoDato.BOOLEANO: "un valor lógico",
}


def nombre_tipo(tipo: TipoDato) -> str:
    return _NOMBRE_TIPO[tipo]


def texto_literal(literal: Literal) -> str:
    """El literal tal como lo escribiría el analista: 5000, 'WEB', VERDADERO."""
    if isinstance(literal.valor, bool):
        return "VERDADERO" if literal.valor else "FALSO"
    if isinstance(literal.valor, str):
        return f"'{literal.valor}'"
    return str(literal.valor)


def texto_nodo(nodo: Nodo) -> str:
    if isinstance(nodo, Identificador):
        return nodo.nombre
    if isinstance(nodo, Literal):
        return texto_literal(nodo)
    return "la expresión"


def texto_con_articulo(nodo: Nodo) -> str:
    """'el número 5000', 'el texto 'WEB'', 'el campo MONTO_TX'."""
    if isinstance(nodo, Identificador):
        return f"el campo {nodo.nombre}"
    if isinstance(nodo, Literal):
        clase = {"NUMERO": "el número", "CADENA": "el texto", "BOOLEANO": "el valor lógico"}
        return f"{clase[nodo.tipo_lexico]} {texto_literal(nodo)}"
    return "la expresión"


def es_numerico_literal(nodo: Nodo, valor: int | float) -> bool:
    return (
        isinstance(nodo, Literal)
        and nodo.tipo_lexico == "NUMERO"
        and not isinstance(nodo.valor, bool)
        and nodo.valor == valor
    )
