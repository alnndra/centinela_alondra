"""Evaluador del AST sobre transacciones (simulación).

Cada regla se convierte una sola vez en una cadena de funciones (cierres) y luego se aplica a
cada transacción. Es un intérprete del AST: no hay ``eval`` ni ``exec`` (RNF6). Sus decisiones
deben coincidir con las del Python generado (§14, equivalencia).
"""

# ruff: noqa: N802  (el Visitor despacha por nombre de clase: visitar_<Nodo>)

import operator
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Literal,
    Negacion,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
    Visitor,
)
from centinela.domain.catalogo import CAMPOS, CampoCatalogo
from centinela.domain.orden import ordenar_reglas
from centinela.domain.tipos import Accion

Transaccion = Mapping[str, Any]  # claves = columnas del catálogo (monto_tx, pais_origen, …)
Evaluable = Callable[[Transaccion], Any]

_ARITMETICOS: Mapping[str, Callable[[Any, Any], Any]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}
_RELACIONALES: Mapping[str, Callable[[Any, Any], bool]] = {
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
}


class _Compilador(Visitor[Evaluable]):
    def __init__(self, catalogo: Mapping[str, CampoCatalogo]) -> None:
        self._catalogo = catalogo

    def visitar_Identificador(self, nodo: Identificador) -> Evaluable:
        campo = self._catalogo.get(nodo.nombre)
        if campo is None:
            raise ValueError(f"El campo '{nodo.nombre}' no pertenece al catálogo")
        columna = campo.columna_sql
        return lambda tx: tx[columna]

    def visitar_Literal(self, nodo: Literal) -> Evaluable:
        valor = nodo.valor
        return lambda tx: valor

    def visitar_OpAritmetico(self, nodo: OpAritmetico) -> Evaluable:
        op, izq, der = _ARITMETICOS[nodo.op], self.visitar(nodo.izq), self.visitar(nodo.der)
        return lambda tx: op(izq(tx), der(tx))

    def visitar_Comparacion(self, nodo: Comparacion) -> Evaluable:
        op, izq, der = _RELACIONALES[nodo.op], self.visitar(nodo.izq), self.visitar(nodo.der)
        return lambda tx: op(izq(tx), der(tx))

    def visitar_Pertenencia(self, nodo: Pertenencia) -> Evaluable:
        expr = self.visitar(nodo.expr)
        valores = tuple(v.valor for v in nodo.lista.valores)
        return lambda tx: expr(tx) in valores

    def visitar_Negacion(self, nodo: Negacion) -> Evaluable:
        expr = self.visitar(nodo.expr)
        return lambda tx: not expr(tx)

    def visitar_OpLogico(self, nodo: OpLogico) -> Evaluable:
        izq, der = self.visitar(nodo.izq), self.visitar(nodo.der)
        if nodo.op == "Y":
            return lambda tx: izq(tx) and der(tx)
        return lambda tx: izq(tx) or der(tx)


@dataclass(frozen=True)
class Decision:
    accion: Accion
    regla: Regla | None  # None: ninguna regla se cumplió y se permitió por defecto


class Evaluador:
    def __init__(self, programa: Programa, catalogo: Mapping[str, CampoCatalogo] | None = None):
        compilador = _Compilador(CAMPOS if catalogo is None else catalogo)
        self._reglas = [
            (regla, compilador.visitar(regla.condicion))
            for regla in ordenar_reglas(programa.reglas)
        ]

    def decidir(self, tx: Transaccion) -> Decision:
        """La primera regla (en orden de evaluación) cuya condición se cumple decide."""
        for regla, condicion in self._reglas:
            if condicion(tx):
                return Decision(regla.accion, regla)
        return Decision(Accion.PERMITIR, None)

    def evaluar(self, tx: Transaccion) -> str:
        return self.decidir(tx).accion.value
