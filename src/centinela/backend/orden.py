"""Orden de evaluación de las reglas (§7.1).

Prioridad ascendente (las reglas sin prioridad van al final), luego severidad de la acción
(BLOQUEAR > REVISAR > PERMITIR) y por último el orden de aparición. La primera regla cuya
condición se cumple decide; si ninguna se cumple, la transacción se permite.
"""

from collections.abc import Sequence

from centinela.domain.ast import Regla


def ordenar_reglas(reglas: Sequence[Regla]) -> list[Regla]:
    def clave(par: tuple[int, Regla]) -> tuple[bool, int, int, int]:
        indice, regla = par
        sin_prioridad = regla.prioridad is None
        return (sin_prioridad, regla.prioridad or 0, regla.accion.rango, indice)

    return [regla for _, regla in sorted(enumerate(reglas), key=clave)]
