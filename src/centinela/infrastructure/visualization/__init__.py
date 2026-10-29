"""Diagramas y textos didácticos del proceso de compilación (autómatas, G, derivación, árboles)."""

from centinela.infrastructure.visualization.arboles import (
    svg_arbol_semantico,
    svg_arbol_sintactico,
)
from centinela.infrastructure.visualization.automatas import datos_automata, svg_automata
from centinela.infrastructure.visualization.derivacion import derivar
from centinela.infrastructure.visualization.gramatica import GRAMATICA, Gramatica
from centinela.infrastructure.visualization.render import GraphvizNoDisponibleError

__all__ = [
    "GRAMATICA",
    "Gramatica",
    "GraphvizNoDisponibleError",
    "datos_automata",
    "derivar",
    "svg_arbol_semantico",
    "svg_arbol_sintactico",
    "svg_automata",
]
