"""AST de CENTINELA (§4.2) y Visitor genérico.

Todos los nodos llevan ``pos`` y un ``tipo`` mutable que llena el analizador semántico
(el AST anotado es el árbol semántico).
"""

from collections.abc import Iterator
from dataclasses import dataclass

from centinela.domain.tipos import Accion, Posicion, TipoDato


@dataclass(kw_only=True)
class Nodo:
    pos: Posicion
    tipo: TipoDato | None = None

    def hijos(self) -> tuple["Nodo", ...]:
        return ()


class Expresion(Nodo):
    """Marca los nodos que producen un valor (condiciones y operandos)."""


@dataclass
class Literal(Expresion):
    valor: int | float | str | bool
    tipo_lexico: str  # NUMERO | CADENA | BOOLEANO


@dataclass
class Identificador(Expresion):
    nombre: str


@dataclass
class OpAritmetico(Expresion):
    op: str  # + - * /
    izq: Expresion
    der: Expresion

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.izq, self.der)


@dataclass
class Comparacion(Expresion):
    op: str  # > < >= <= == !=
    izq: Expresion
    der: Expresion

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.izq, self.der)


@dataclass
class Lista(Nodo):
    valores: list[Literal]
    tipo_esperado: TipoDato | None = None  # atributo heredado ↓

    def hijos(self) -> tuple[Nodo, ...]:
        return tuple(self.valores)


@dataclass
class Pertenencia(Expresion):
    expr: Expresion
    lista: Lista

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.expr, self.lista)


@dataclass
class Negacion(Expresion):
    expr: Expresion

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.expr,)


@dataclass
class OpLogico(Expresion):
    op: str  # 'Y' | 'O'
    izq: Expresion
    der: Expresion

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.izq, self.der)


@dataclass
class Regla(Nodo):
    nombre: str | None
    prioridad: int | None
    condicion: Expresion
    accion: Accion

    def hijos(self) -> tuple[Nodo, ...]:
        return (self.condicion,)


@dataclass
class Programa(Nodo):
    reglas: list[Regla]

    def hijos(self) -> tuple[Nodo, ...]:
        return tuple(self.reglas)


def recorrer(nodo: Nodo) -> Iterator[Nodo]:
    """Recorrido en preorden."""
    yield nodo
    for hijo in nodo.hijos():
        yield from recorrer(hijo)


class Visitor[T]:
    """Despacha por nombre de clase: ``visitar_OpLogico``, ``visitar_Literal``, etc."""

    def visitar(self, nodo: Nodo) -> T:
        metodo = getattr(self, f"visitar_{type(nodo).__name__}", None)
        if metodo is None:
            return self.visitar_generico(nodo)
        resultado: T = metodo(nodo)
        return resultado

    def visitar_generico(self, nodo: Nodo) -> T:
        raise NotImplementedError(f"No hay método visitar_{type(nodo).__name__}")
