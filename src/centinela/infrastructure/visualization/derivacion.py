"""Derivación más a la izquierda en estilo BNF (§4.3).

El árbol de ANTLR usa EBNF (``X (op X)*``); la gramática G del TF usa BNF recursiva por la
izquierda (``X → X op X | X``). Antes de derivar se reescribe cada repetición como una cadena
izquierda, así ``R ⇒ R op Xn ⇒ … ⇒ X1 op X2 … op Xn``. Se muestran nombres de token, no lexemas.

Solo se deriva la primera regla del programa (``PROGRAMA ⇒ REGLA``).
"""

from centinela.domain.resultado import NodoArbol

_RECURSIVOS_IZQUIERDA = frozenset({"CONDICION", "TERMINO_LOGICO", "EXPR_ARIT", "TERMINO"})


def _plegar_izquierda(nombre: str, hijos: list[NodoArbol]) -> NodoArbol:
    """[x1, op, x2, op, x3] -> N(N(N(x1) op x2) op x3)."""
    actual = NodoArbol(nombre, hijos=[hijos[0]])
    for i in range(1, len(hijos), 2):
        actual = NodoArbol(nombre, hijos=[actual, hijos[i], hijos[i + 1]])
    return actual


def a_bnf(nodo: NodoArbol) -> NodoArbol:
    """Reescribe el árbol de ANTLR (EBNF) como árbol de derivación de G (BNF)."""
    if nodo.lexema is not None:
        return nodo
    hijos = [a_bnf(h) for h in nodo.hijos]
    if nodo.nombre in _RECURSIVOS_IZQUIERDA:
        return _plegar_izquierda(nodo.nombre, hijos)
    if nodo.nombre == "LISTA":
        # LISTA → COR_IZQ VALORES COR_DER  y  VALORES → VALORES COMA VALOR | VALOR
        valores = _plegar_izquierda("VALORES", hijos[1:-1])
        return NodoArbol("LISTA", hijos=[hijos[0], valores, hijos[-1]])
    return NodoArbol(nodo.nombre, hijos=hijos)


def derivar(arbol: NodoArbol) -> list[str]:
    """Pasos de la derivación; el primero es ``PROGRAMA ⇒ REGLA`` y los demás empiezan con ``⇒``."""
    regla = next((h for h in arbol.hijos if h.nombre == "REGLA"), None)
    if regla is None:
        return []
    forma = [a_bnf(regla)]
    pasos = [f"PROGRAMA ⇒ {regla.nombre}"]
    while (i := next((k for k, n in enumerate(forma) if n.lexema is None), None)) is not None:
        forma[i : i + 1] = forma[i].hijos
        pasos.append("⇒ " + " ".join(n.nombre for n in forma))
    return pasos
