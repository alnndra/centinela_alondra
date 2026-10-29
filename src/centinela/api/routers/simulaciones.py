"""Simulación de las reglas activas sobre transacciones sintéticas (RF13)."""

from fastapi import APIRouter

from centinela.api.deps import Simulacion
from centinela.api.schemas import ResumenSimulacionSchema, SimulacionPeticion

router = APIRouter(prefix="/simulaciones", tags=["Simulación y dashboard"])


@router.post("", summary="Simula las reglas activas sobre un lote sintético")
def simular(peticion: SimulacionPeticion, simulacion: Simulacion) -> ResumenSimulacionSchema:
    resumen = simulacion.simular(peticion.n_transacciones, peticion.semilla)
    return ResumenSimulacionSchema.model_validate(resumen)
