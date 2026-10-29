"""Verificador de tipos: definición dirigida por la sintaxis (§5.3).

Anota el AST (el AST anotado es el árbol semántico):
  * atributo sintetizado ``tipo`` (↑): de las hojas hacia la raíz;
  * atributo heredado ``Lista.tipo_esperado`` (↓): del operando izquierdo de EN a la lista.
No emite diagnósticos: eso lo hacen las reglas SEM de ``checks/``. Un nodo cuyo tipo no se puede
determinar queda en ``None`` para que un error no provoque errores en cascada.
"""

# ruff: noqa: N802  (el Visitor despacha por nombre de clase: visitar_<Nodo>)

from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Lista,
    Literal,
    Negacion,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
    Visitor,
)
from centinela.domain.tipos import TipoDato
from centinela.semantic.symbol_table import TablaSimbolos

_TIPO_LEXICO = {
    "NUMERO": TipoDato.NUMERICO,
    "CADENA": TipoDato.CADENA,
    "BOOLEANO": TipoDato.BOOLEANO,
}


class VerificadorTipos(Visitor[TipoDato | None]):
    def __init__(self, tabla: TablaSimbolos) -> None:
        self._tabla = tabla

    def visitar_Programa(self, nodo: Programa) -> TipoDato | None:
        for regla in nodo.reglas:
            self.visitar(regla)
        return None

    def visitar_Regla(self, nodo: Regla) -> TipoDato | None:
        self.visitar(nodo.condicion)
        return None

    def visitar_Literal(self, nodo: Literal) -> TipoDato | None:
        nodo.tipo = _TIPO_LEXICO[nodo.tipo_lexico]
        return nodo.tipo

    def visitar_Identificador(self, nodo: Identificador) -> TipoDato | None:
        campo = self._tabla.buscar(nodo.nombre)
        nodo.tipo = campo.tipo if campo is not None else None
        return nodo.tipo

    def visitar_OpAritmetico(self, nodo: OpAritmetico) -> TipoDato | None:
        izq, der = self.visitar(nodo.izq), self.visitar(nodo.der)
        numerico = izq is TipoDato.NUMERICO and der is TipoDato.NUMERICO
        nodo.tipo = TipoDato.NUMERICO if numerico else None
        return nodo.tipo

    def visitar_Comparacion(self, nodo: Comparacion) -> TipoDato | None:
        self.visitar(nodo.izq)
        self.visitar(nodo.der)
        nodo.tipo = TipoDato.BOOLEANO
        return nodo.tipo

    def visitar_Pertenencia(self, nodo: Pertenencia) -> TipoDato | None:
        nodo.lista.tipo_esperado = self.visitar(nodo.expr)  # heredado ↓
        self.visitar(nodo.lista)
        nodo.tipo = TipoDato.BOOLEANO
        return nodo.tipo

    def visitar_Lista(self, nodo: Lista) -> TipoDato | None:
        for valor in nodo.valores:
            self.visitar(valor)
        return None

    def visitar_OpLogico(self, nodo: OpLogico) -> TipoDato | None:
        self.visitar(nodo.izq)
        self.visitar(nodo.der)
        nodo.tipo = TipoDato.BOOLEANO
        return nodo.tipo

    def visitar_Negacion(self, nodo: Negacion) -> TipoDato | None:
        self.visitar(nodo.expr)
        nodo.tipo = TipoDato.BOOLEANO
        return nodo.tipo
