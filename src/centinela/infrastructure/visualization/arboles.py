"""Árbol sintáctico (concreto) y árbol semántico (AST anotado con ↑ y ↓) en SVG."""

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
from centinela.domain.resultado import NodoArbol
from centinela.domain.tipos import TipoDato
from centinela.infrastructure.visualization.dot import ConstructorDot
from centinela.infrastructure.visualization.render import (
    COLOR_NO_TERMINAL,
    COLOR_OPERACION,
    COLOR_SALIDA,
    a_svg,
)

_OPERADORES = frozenset({"OP_AND", "OP_OR", "OP_NOT", "OP_RELACIONAL", "OP_SUMA", "OP_MULT", "EN"})
_AZUL_HEREDADO = "#2B4C86"


# ---------------------------------------------------------------- árbol sintáctico
def _etiqueta_terminal(nodo: NodoArbol) -> str:
    return nodo.nombre if nodo.lexema == nodo.nombre else f"{nodo.lexema}\n({nodo.nombre})"


def dot_arbol_sintactico(arbol: NodoArbol) -> str:
    g = ConstructorDot(rankdir="TB", ordering="out", nodesep="0.3")

    def agregar(nodo: NodoArbol) -> str:
        if nodo.lexema is not None:
            relleno = COLOR_OPERACION if nodo.nombre in _OPERADORES else COLOR_SALIDA
            id_ = g.nodo(
                _etiqueta_terminal(nodo), relleno=relleno, forma="ellipse", estilo="filled"
            )
        else:
            id_ = g.nodo(nodo.nombre, relleno=COLOR_NO_TERMINAL)
        for hijo in nodo.hijos:
            g.arista(id_, agregar(hijo))
        return id_

    agregar(arbol)
    return g.texto()


def svg_arbol_sintactico(arbol: NodoArbol) -> str:
    return a_svg(dot_arbol_sintactico(arbol))


# ---------------------------------------------------------------- árbol semántico
def _tipo(tipo: TipoDato | None) -> str:
    return tipo.value if tipo is not None else "?"


class _ArbolSemantico(Visitor[str]):
    """Cada visita dibuja el nodo y devuelve su id para enlazarlo con el padre."""

    def __init__(self, g: ConstructorDot) -> None:
        self._g = g

    def _operacion(
        self, etiqueta: str, nodo: OpLogico | Comparacion | OpAritmetico, *hijos: str
    ) -> str:
        id_ = self._g.nodo(f"{etiqueta}\ntipo ↑ = {_tipo(nodo.tipo)}", relleno=COLOR_OPERACION)
        for hijo in hijos:
            self._g.arista(id_, hijo)
        return id_

    def visitar_Programa(self, nodo: Programa) -> str:
        id_ = self._g.nodo("PROGRAMA", relleno=COLOR_NO_TERMINAL)
        for regla in nodo.reglas:
            self._g.arista(id_, self.visitar(regla))
        return id_

    def visitar_Regla(self, nodo: Regla) -> str:
        lineas = ["REGLA"]
        if nodo.nombre is not None:
            lineas.append(f"nombre = '{nodo.nombre}'")
        if nodo.prioridad is not None:
            lineas.append(f"prioridad = {nodo.prioridad}")
        id_ = self._g.nodo("\n".join(lineas), relleno=COLOR_NO_TERMINAL)
        self._g.arista(id_, self.visitar(nodo.condicion), "condición")
        accion = self._g.nodo(
            f"{nodo.accion.value}\n(ACCION)", relleno=COLOR_SALIDA, forma="ellipse", estilo="filled"
        )
        self._g.arista(id_, accion, "acción")
        return id_

    def visitar_OpLogico(self, nodo: OpLogico) -> str:
        nombre = "OP_AND" if nodo.op == "Y" else "OP_OR"
        return self._operacion(
            f"{nodo.op} ({nombre})", nodo, self.visitar(nodo.izq), self.visitar(nodo.der)
        )

    def visitar_Negacion(self, nodo: Negacion) -> str:
        id_ = self._g.nodo(f"NO (OP_NOT)\ntipo ↑ = {_tipo(nodo.tipo)}", relleno=COLOR_OPERACION)
        self._g.arista(id_, self.visitar(nodo.expr))
        return id_

    def visitar_Comparacion(self, nodo: Comparacion) -> str:
        return self._operacion(nodo.op, nodo, self.visitar(nodo.izq), self.visitar(nodo.der))

    def visitar_OpAritmetico(self, nodo: OpAritmetico) -> str:
        return self._operacion(nodo.op, nodo, self.visitar(nodo.izq), self.visitar(nodo.der))

    def visitar_Pertenencia(self, nodo: Pertenencia) -> str:
        id_ = self._g.nodo(f"EN\ntipo ↑ = {_tipo(nodo.tipo)}", relleno=COLOR_OPERACION)
        expr, lista = self.visitar(nodo.expr), self.visitar(nodo.lista)
        self._g.arista(id_, expr)
        self._g.arista(id_, lista)
        # el tipo del operando izquierdo baja hasta la lista (atributo heredado)
        self._g.arista(expr, lista, "↓", style="dashed", color=_AZUL_HEREDADO, constraint="false")
        return id_

    def visitar_Lista(self, nodo: Lista) -> str:
        etiqueta = f"LISTA\ntipoEsperado ↓ = {_tipo(nodo.tipo_esperado)}\n(heredado)"
        id_ = self._g.nodo(etiqueta, relleno=COLOR_NO_TERMINAL)
        for valor in nodo.valores:
            self._g.arista(id_, self.visitar(valor))
        return id_

    def visitar_Identificador(self, nodo: Identificador) -> str:
        etiqueta = f"{nodo.nombre}\ntipo ↑ = {_tipo(nodo.tipo)}\n(tabla de símbolos)"
        return self._g.nodo(etiqueta, relleno=COLOR_SALIDA, forma="ellipse", estilo="filled")

    def visitar_Literal(self, nodo: Literal) -> str:
        if isinstance(nodo.valor, bool):
            texto = "VERDADERO" if nodo.valor else "FALSO"
        elif isinstance(nodo.valor, str):
            texto = f"'{nodo.valor}'"
        else:
            texto = str(nodo.valor)
        etiqueta = f"{texto}\ntipo ↑ = {_tipo(nodo.tipo)}"
        return self._g.nodo(etiqueta, relleno=COLOR_SALIDA, forma="ellipse", estilo="filled")


def dot_arbol_semantico(programa: Programa) -> str:
    """AST anotado. Con una sola regla la raíz es REGLA; con varias, PROGRAMA."""
    g = ConstructorDot(rankdir="TB", ordering="out", nodesep="0.3")
    raiz = programa.reglas[0] if len(programa.reglas) == 1 else programa
    _ArbolSemantico(g).visitar(raiz)
    return g.texto()


def svg_arbol_semantico(programa: Programa) -> str:
    return a_svg(dot_arbol_semantico(programa))
