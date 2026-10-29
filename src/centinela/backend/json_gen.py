"""Traductor a JSON: serializa el AST anotado (§7.2), en orden de aparición."""

# ruff: noqa: N802  (el Visitor despacha por nombre de clase: visitar_<Nodo>)

import json
from typing import Any

from centinela.backend.base import ORIGEN_POR_DEFECTO
from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Lista,
    Literal,
    Negacion,
    Nodo,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
    Visitor,
)

Json = dict[str, Any]


def _pos(nodo: Nodo) -> Json:
    return {"linea": nodo.pos.linea, "columna": nodo.pos.columna}


def _tipo(nodo: Nodo) -> str | None:
    return nodo.tipo.value if nodo.tipo is not None else None


class SerializadorAst(Visitor[Json]):
    def _expresion(self, clase: str, nodo: Nodo, /, **campos: Any) -> Json:
        return {"nodo": clase, **campos, "tipo": _tipo(nodo), "pos": _pos(nodo)}

    def visitar_Programa(self, nodo: Programa) -> Json:
        return {
            "nodo": "Programa",
            "reglas": [self.visitar(r) for r in nodo.reglas],
            "pos": _pos(nodo),
        }

    def visitar_Regla(self, nodo: Regla) -> Json:
        return {
            "nodo": "Regla",
            "nombre": nodo.nombre,
            "prioridad": nodo.prioridad,
            "accion": nodo.accion.value,
            "condicion": self.visitar(nodo.condicion),
            "pos": _pos(nodo),
        }

    def visitar_OpLogico(self, nodo: OpLogico) -> Json:
        return self._expresion(
            "OpLogico", nodo, op=nodo.op, izq=self.visitar(nodo.izq), der=self.visitar(nodo.der)
        )

    def visitar_Negacion(self, nodo: Negacion) -> Json:
        return self._expresion("Negacion", nodo, expr=self.visitar(nodo.expr))

    def visitar_Comparacion(self, nodo: Comparacion) -> Json:
        return self._expresion(
            "Comparacion", nodo, op=nodo.op, izq=self.visitar(nodo.izq), der=self.visitar(nodo.der)
        )

    def visitar_Pertenencia(self, nodo: Pertenencia) -> Json:
        return self._expresion(
            "Pertenencia", nodo, expr=self.visitar(nodo.expr), lista=self.visitar(nodo.lista)
        )

    def visitar_Lista(self, nodo: Lista) -> Json:
        esperado = nodo.tipo_esperado.value if nodo.tipo_esperado is not None else None
        return {
            "nodo": "Lista",
            "valores": [self.visitar(v) for v in nodo.valores],
            "tipo_esperado": esperado,
            "pos": _pos(nodo),
        }

    def visitar_OpAritmetico(self, nodo: OpAritmetico) -> Json:
        return self._expresion(
            "OpAritmetico", nodo, op=nodo.op, izq=self.visitar(nodo.izq), der=self.visitar(nodo.der)
        )

    def visitar_Identificador(self, nodo: Identificador) -> Json:
        return self._expresion("Identificador", nodo, nombre=nodo.nombre)

    def visitar_Literal(self, nodo: Literal) -> Json:
        return self._expresion("Literal", nodo, valor=nodo.valor, tipo_lexico=nodo.tipo_lexico)


class TraductorJson:
    nombre = "json"

    def traducir(self, programa: Programa, origen: str = ORIGEN_POR_DEFECTO) -> str:
        return json.dumps(SerializadorAst().visitar(programa), ensure_ascii=False, indent=2) + "\n"
