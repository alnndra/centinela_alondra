"""Métricas del dashboard."""

from fastapi import APIRouter

from centinela.api.deps import Metricas
from centinela.api.schemas import MetricasSchema

router = APIRouter(prefix="/dashboard", tags=["Simulación y dashboard"])


@router.get("/metricas", summary="Compilaciones, errores por fase/código, decisiones y latencias")
def metricas(servicio: Metricas) -> MetricasSchema:
    return MetricasSchema.model_validate(servicio.dashboard())
