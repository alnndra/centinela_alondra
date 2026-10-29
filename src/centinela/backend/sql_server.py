"""Traductor a T-SQL (SQL Server): una vista con un CASE por las reglas ordenadas."""

from typing import ClassVar

from centinela.backend.base import (
    ORIGEN_POR_DEFECTO,
    TraductorExpresiones,
    formatear_numero,
    texto_comentario,
)
from centinela.backend.orden import ordenar_reglas
from centinela.domain.ast import Literal, Programa, Regla
from centinela.domain.catalogo import CampoCatalogo


class ExpresionesSql(TraductorExpresiones):
    conectores: ClassVar = {"Y": " AND ", "O": " OR "}
    negacion: ClassVar = "NOT "
    relacionales: ClassVar = {"==": "=", "!=": "<>"}

    def referencia_campo(self, campo: CampoCatalogo) -> str:
        return f"t.{campo.columna_sql}"

    def literal(self, nodo: Literal) -> str:
        if isinstance(nodo.valor, bool):
            return "1" if nodo.valor else "0"
        if isinstance(nodo.valor, str):
            return "N'" + nodo.valor.replace("'", "''") + "'"
        return formatear_numero(nodo.valor)

    def pertenencia(self, expr: str, valores: list[str]) -> str:
        return f"{expr} IN ({', '.join(valores)})"

    def division(self, izq: str, der: str) -> str:
        # INT / INT es división entera en SQL Server; en Python es real. FLOAT las iguala.
        return f"CAST({izq} AS FLOAT) / {der}"


def descripcion_regla(regla: Regla) -> str:
    base = (
        f"'{regla.nombre}'" if regla.nombre is not None else f"regla de la línea {regla.pos.linea}"
    )
    if regla.prioridad is not None:
        base += f" (prioridad {regla.prioridad})"
    return texto_comentario(base)


class TraductorSql:
    nombre = "sql"

    def __init__(self) -> None:
        self._expresiones = ExpresionesSql()

    def traducir(self, programa: Programa, origen: str = ORIGEN_POR_DEFECTO) -> str:
        lineas = [
            f"-- Generado por CENTINELA a partir de {texto_comentario(origen)}",
            "CREATE OR ALTER VIEW dsl.v_decision_antifraude AS",
            "SELECT t.tx_id,",
            "  CASE",
        ]
        for regla in ordenar_reglas(programa.reglas):
            condicion = self._expresiones.visitar(regla.condicion)
            lineas.append(f"    WHEN {condicion}")
            lineas.append(f"      THEN N'{regla.accion.value}'   -- {descripcion_regla(regla)}")
        lineas += [
            "    ELSE N'PERMITIR'",
            "  END AS decision",
            "FROM dbo.transaccion AS t;",
        ]
        return "\n".join(lineas) + "\n"
