"""SEM010 (advertencia): dos reglas con la misma prioridad y acciones distintas."""

from collections import defaultdict

from centinela.domain.ast import Regla
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico


def _nombre(regla: Regla) -> str:
    return f"'{regla.nombre}'" if regla.nombre is not None else f"de la línea {regla.pos.linea}"


class Sem010:
    codigo = "SEM010"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        por_prioridad: dict[int, list[Regla]] = defaultdict(list)
        for regla in contexto.programa.reglas:
            if regla.prioridad is not None:
                por_prioridad[regla.prioridad].append(regla)
        diagnosticos: list[Diagnostico] = []
        for prioridad, reglas in por_prioridad.items():
            primera = reglas[0]
            distinta = next((r for r in reglas if r.accion is not primera.accion), None)
            if distinta is not None:
                diagnosticos.append(
                    crear(
                        self.codigo,
                        distinta.pos.linea,
                        distinta.pos.columna,
                        nombre_a=_nombre(primera),
                        nombre_b=_nombre(distinta),
                        prioridad=prioridad,
                    )
                )
        return diagnosticos
