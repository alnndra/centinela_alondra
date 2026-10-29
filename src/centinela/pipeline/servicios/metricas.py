"""Servicio de métricas del dashboard (§10: /dashboard/metricas)."""

from dataclasses import dataclass
from datetime import datetime

from centinela.pipeline.servicios.estadistica import percentil
from centinela.pipeline.servicios.puertos import UnidadDeTrabajo
from centinela.pipeline.servicios.simulacion import ACCIONES


@dataclass(frozen=True)
class MetricasDashboard:
    compilaciones: dict[str, int]  # total, exitosas, con_error
    errores_por_fase: dict[str, int]
    errores_por_codigo: dict[str, int]
    decisiones: dict[str, int]  # de la última simulación
    simulacion_id: str | None
    simulacion_fecha: datetime | None  # las decisiones son una foto de ese momento
    latencia_compilacion_ms: dict[str, float]  # p50, p95


class ServicioMetricas:
    def __init__(self, uow: UnidadDeTrabajo) -> None:
        self._uow = uow

    def dashboard(self) -> MetricasDashboard:
        resumen = self._uow.compilaciones.resumen()
        simulacion_id = self._uow.simulaciones.ultima_simulacion()
        conteo = self._uow.simulaciones.conteo_decisiones(simulacion_id) if simulacion_id else {}
        return MetricasDashboard(
            compilaciones={
                "total": resumen.total,
                "exitosas": resumen.exitosas,
                "con_error": resumen.total - resumen.exitosas,
            },
            errores_por_fase={
                fase: resumen.errores_por_fase.get(fase, 0)
                for fase in ("LEXICO", "SINTACTICO", "SEMANTICO")
            },
            errores_por_codigo=dict(sorted(resumen.errores_por_codigo.items())),
            decisiones={accion: conteo.get(accion, 0) for accion in ACCIONES},
            simulacion_id=simulacion_id,
            simulacion_fecha=(
                self._uow.simulaciones.fecha_simulacion(simulacion_id) if simulacion_id else None
            ),
            latencia_compilacion_ms={
                "p50": percentil(resumen.tiempos_ms, 50),
                "p95": percentil(resumen.tiempos_ms, 95),
            },
        )
