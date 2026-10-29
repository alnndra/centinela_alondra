"""Analizador semántico: anota el AST con tipos y aplica las reglas SEM001–SEM010."""

from collections.abc import Sequence
from dataclasses import dataclass

from centinela.domain.ast import Programa
from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico
from centinela.semantic.checks import CHECKS, Check, ContextoSemantico
from centinela.semantic.symbol_table import TablaSimbolos
from centinela.semantic.type_checker import VerificadorTipos


@dataclass
class ResultadoSemantico:
    diagnosticos: list[Diagnostico]
    simbolos_usados: list[CampoCatalogo]


def analizar(
    programa: Programa,
    tabla: TablaSimbolos | None = None,
    checks: Sequence[Check] = CHECKS,
) -> ResultadoSemantico:
    """Modifica ``programa`` (llena ``tipo`` y ``tipo_esperado``) y devuelve los diagnósticos."""
    tabla = tabla or TablaSimbolos()
    VerificadorTipos(tabla).visitar(programa)
    contexto = ContextoSemantico(programa, tabla)
    diagnosticos = [d for check in checks for d in check.verificar(contexto)]
    diagnosticos.sort(key=lambda d: (d.linea, d.columna, d.codigo))
    return ResultadoSemantico(diagnosticos, tabla.usados(programa))
