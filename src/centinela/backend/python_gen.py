"""Traductor a Python: la función ``evaluar(tx)``.

El código generado es un artefacto para mostrar o descargar. La simulación usa
``runtime/evaluator.py`` (intérprete del AST), nunca ``exec``/``eval``.
"""

import json
from typing import ClassVar

from centinela.backend.base import (
    ORIGEN_POR_DEFECTO,
    TraductorExpresiones,
    formatear_numero,
)
from centinela.backend.orden import ordenar_reglas
from centinela.backend.sql_server import descripcion_regla
from centinela.domain.ast import Literal, Programa
from centinela.domain.catalogo import CampoCatalogo


class ExpresionesPython(TraductorExpresiones):
    conectores: ClassVar = {"Y": " and ", "O": " or "}
    negacion: ClassVar = "not "

    def referencia_campo(self, campo: CampoCatalogo) -> str:
        return f'tx["{campo.columna_sql}"]'

    def literal(self, nodo: Literal) -> str:
        if isinstance(nodo.valor, bool):
            return "True" if nodo.valor else "False"
        if isinstance(nodo.valor, str):
            return json.dumps(nodo.valor, ensure_ascii=False)
        return formatear_numero(nodo.valor)

    def pertenencia(self, expr: str, valores: list[str]) -> str:
        coma_final = "," if len(valores) == 1 else ""  # ("VE",) es una tupla; ("VE") no
        return f"{expr} in ({', '.join(valores)}{coma_final})"


class TraductorPython:
    nombre = "python"

    def __init__(self) -> None:
        self._expresiones = ExpresionesPython()

    def traducir(self, programa: Programa, origen: str = ORIGEN_POR_DEFECTO) -> str:
        lineas = ["def evaluar(tx: dict) -> str:"]
        for regla in ordenar_reglas(programa.reglas):
            lineas.append(f"    # {descripcion_regla(regla)}")
            lineas.append(f"    if {self._expresiones.visitar(regla.condicion)}:")
            lineas.append(f'        return "{regla.accion.value}"')
        lineas.append('    return "PERMITIR"')
        return "\n".join(lineas) + "\n"
