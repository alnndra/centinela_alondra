"""SEM009 (advertencia): condición contradictoria sobre un mismo campo.

En una conjunción ``Y`` se juntan las restricciones ``campo op literal`` de cada campo; si el
intervalo resultante es vacío (``MONTO_TX > 100 Y MONTO_TX < 50``) o hay dos igualdades
distintas, la condición nunca se cumple. Las ramas ``O`` se analizan por separado y la
negación no se examina.
"""

from collections import defaultdict

from centinela.domain.ast import Comparacion, Expresion, Identificador, Literal, OpLogico
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico
from centinela.semantic.symbol_table import TablaSimbolos

_INVERSO = {">": "<", "<": ">", ">=": "<=", "<=": ">=", "==": "==", "!=": "!="}

Valor = int | float | str | bool
Restriccion = tuple[str, Valor]  # (operador, literal) sobre un campo


def _hojas_y(nodo: Expresion) -> list[Expresion]:
    if isinstance(nodo, OpLogico) and nodo.op == "Y":
        return _hojas_y(nodo.izq) + _hojas_y(nodo.der)
    return [nodo]


def _restriccion(c: Comparacion, tabla: TablaSimbolos) -> tuple[str, Restriccion] | None:
    """``campo op literal`` (o ``literal op campo``) con el literal del tipo del campo."""
    if isinstance(c.izq, Identificador) and isinstance(c.der, Literal):
        nombre, literal, op = c.izq.nombre, c.der, c.op
    elif isinstance(c.izq, Literal) and isinstance(c.der, Identificador):
        nombre, literal, op = c.der.nombre, c.izq, _INVERSO[c.op]
    else:
        return None
    campo = tabla.buscar(nombre)
    if campo is None or literal.tipo is not campo.tipo:
        return None
    return nombre, (op, literal.valor)


def _es_numero(valor: Valor) -> bool:
    return isinstance(valor, int | float) and not isinstance(valor, bool)


def _intervalo_vacio(restricciones: list[Restriccion]) -> bool:
    inf: tuple[float, bool] | None = None  # (límite inferior, incluido)
    sup: tuple[float, bool] | None = None
    for op, valor in restricciones:
        if not isinstance(valor, int | float) or isinstance(valor, bool):
            continue
        if op in (">", ">=", "=="):
            incluido = op != ">"
            if inf is None or valor > inf[0] or (valor == inf[0] and not incluido):
                inf = (valor, incluido)
        if op in ("<", "<=", "=="):
            incluido = op != "<"
            if sup is None or valor < sup[0] or (valor == sup[0] and not incluido):
                sup = (valor, incluido)
    if inf is None or sup is None:
        return False
    return inf[0] > sup[0] or (inf[0] == sup[0] and not (inf[1] and sup[1]))


def _contradictorio(restricciones: list[Restriccion]) -> bool:
    iguales = {v for op, v in restricciones if op == "=="}
    distintos = {v for op, v in restricciones if op == "!="}
    if len(iguales) > 1 or iguales & distintos:
        return True
    return _intervalo_vacio([r for r in restricciones if _es_numero(r[1])])


class Sem009:
    codigo = "SEM009"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        diagnosticos: list[Diagnostico] = []
        for regla in contexto.programa.reglas:
            self._recorrer(regla.condicion, contexto.tabla, diagnosticos)
        return diagnosticos

    def _recorrer(self, nodo: Expresion, tabla: TablaSimbolos, salida: list[Diagnostico]) -> None:
        if not isinstance(nodo, OpLogico):
            return
        if nodo.op == "O":
            self._recorrer(nodo.izq, tabla, salida)
            self._recorrer(nodo.der, tabla, salida)
            return
        hojas = _hojas_y(nodo)
        por_campo: dict[str, list[Restriccion]] = defaultdict(list)
        for hoja in hojas:
            if isinstance(hoja, Comparacion) and (r := _restriccion(hoja, tabla)) is not None:
                por_campo[r[0]].append(r[1])
        salida.extend(
            crear(self.codigo, nodo.pos.linea, nodo.pos.columna, campo=campo)
            for campo, restricciones in por_campo.items()
            if _contradictorio(restricciones)
        )
        for hoja in hojas:
            self._recorrer(hoja, tabla, salida)
