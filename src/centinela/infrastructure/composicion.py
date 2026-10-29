"""Ensamblado del núcleo con la infraestructura (lo usan la CLI y la API).

El núcleo no puede importar ``infrastructure``; aquí se le inyecta lo que necesita.
"""

from centinela.infrastructure.visualization.derivacion import derivar
from centinela.pipeline.compiler import Compilador
from centinela.semantic.symbol_table import TablaSimbolos


def crear_compilador(tabla: TablaSimbolos | None = None) -> Compilador:
    """Compilador completo: además del núcleo, genera la derivación BNF del árbol sintáctico."""
    return Compilador(tabla, derivacion=derivar)
