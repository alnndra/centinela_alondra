"""SEM008: los nombres de regla deben ser únicos en el programa."""

from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico


class Sem008:
    codigo = "SEM008"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        vistos: set[str] = set()
        diagnosticos: list[Diagnostico] = []
        for regla in contexto.programa.reglas:
            if regla.nombre is None:
                continue
            if regla.nombre in vistos:
                diagnosticos.append(
                    crear(
                        self.codigo,
                        regla.pos.linea,
                        regla.pos.columna,
                        nombre=f"'{regla.nombre}'",
                    )
                )
            vistos.add(regla.nombre)
        return diagnosticos
