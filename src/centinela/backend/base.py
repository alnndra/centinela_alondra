"""Contrato de los traductores y recorrido común de expresiones (esquema de traducción §7).

Seguridad (RNF6): el código destino se arma solo desde el AST validado; los identificadores
salen del catálogo (lista blanca) y los literales se escapan en cada traductor.
"""

# ruff: noqa: N802  (el Visitor despacha por nombre de clase: visitar_<Nodo>)

from collections.abc import Mapping
from decimal import Decimal
from typing import ClassVar, Protocol

from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Literal,
    Negacion,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Visitor,
)
from centinela.domain.catalogo import CAMPOS, CampoCatalogo

ORIGEN_POR_DEFECTO = "reglas.cnl"


class Traductor(Protocol):
    """Un objetivo de traducción: ``sql``, ``python`` o ``json``."""

    nombre: str

    def traducir(self, programa: Programa, origen: str = ORIGEN_POR_DEFECTO) -> str: ...


def formatear_numero(valor: int | float) -> str:
    """Número sin notación científica, válido tanto en T-SQL como en Python."""
    if isinstance(valor, int):
        return str(valor)
    return format(Decimal(repr(valor)), "f")


def texto_comentario(texto: str) -> str:
    """Un comentario de una línea no puede contener saltos de línea ni caracteres de control."""
    return "".join(c if c.isprintable() else " " for c in texto)


_PRECEDENCIA = {"+": 1, "-": 1, "*": 2, "/": 2}


class TraductorExpresiones(Visitor[str]):
    """Recorre una condición y sintetiza el texto destino de abajo hacia arriba."""

    conectores: ClassVar[Mapping[str, str]]  # 'Y' / 'O' -> ' AND ' / ' OR '
    negacion: ClassVar[str]  # 'NOT ' / 'not '
    relacionales: ClassVar[Mapping[str, str]] = {}  # == y != cuando el destino los escribe distinto

    def __init__(self, catalogo: Mapping[str, CampoCatalogo] | None = None) -> None:
        self._catalogo = CAMPOS if catalogo is None else catalogo

    # ------------------------------------------------------------ a definir por cada destino
    def referencia_campo(self, campo: CampoCatalogo) -> str:
        raise NotImplementedError

    def literal(self, nodo: Literal) -> str:
        raise NotImplementedError

    def pertenencia(self, expr: str, valores: list[str]) -> str:
        raise NotImplementedError

    # ------------------------------------------------------------ comunes
    def visitar_Identificador(self, nodo: Identificador) -> str:
        campo = self._catalogo.get(nodo.nombre)
        if campo is None:  # el semántico ya lo rechazó; esto protege la lista blanca
            raise ValueError(f"El campo '{nodo.nombre}' no pertenece al catálogo")
        return self.referencia_campo(campo)

    def visitar_Literal(self, nodo: Literal) -> str:
        return self.literal(nodo)

    def visitar_OpLogico(self, nodo: OpLogico) -> str:
        return f"({self.visitar(nodo.izq)}){self.conectores[nodo.op]}({self.visitar(nodo.der)})"

    def visitar_Negacion(self, nodo: Negacion) -> str:
        return f"{self.negacion}({self.visitar(nodo.expr)})"

    def visitar_Comparacion(self, nodo: Comparacion) -> str:
        op = self.relacionales.get(nodo.op, nodo.op)
        return f"{self.visitar(nodo.izq)} {op} {self.visitar(nodo.der)}"

    def visitar_Pertenencia(self, nodo: Pertenencia) -> str:
        return self.pertenencia(
            self.visitar(nodo.expr), [self.visitar(v) for v in nodo.lista.valores]
        )

    def visitar_OpAritmetico(self, nodo: OpAritmetico) -> str:
        izq = self._operando(nodo.izq, nodo.op, derecho=False)
        der = self._operando(nodo.der, nodo.op, derecho=True)
        if nodo.op == "/":
            return self.division(izq, der)
        return f"{izq} {nodo.op} {der}"

    def division(self, izq: str, der: str) -> str:
        return f"{izq} / {der}"

    def _operando(self, hijo: object, op_padre: str, *, derecho: bool) -> str:
        """Paréntesis solo cuando lo exige la estructura del AST (el parser los descartó)."""
        texto = self.visitar(hijo)  # type: ignore[arg-type]
        if isinstance(hijo, OpAritmetico):
            p_hijo, p_padre = _PRECEDENCIA[hijo.op], _PRECEDENCIA[op_padre]
            if p_hijo < p_padre or (p_hijo == p_padre and derecho):
                return f"({texto})"
        return texto
