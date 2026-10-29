"""Historial de compilaciones registradas (reglas, reportes y dashboard)."""

from typing import Annotated

from fastapi import APIRouter, Query

from centinela.api.deps import Reglas
from centinela.api.schemas import CompilacionResumen

router = APIRouter(prefix="/compilaciones", tags=["Compilación"])


@router.get("", summary="Lista las compilaciones registradas, de la más reciente a la más antigua")
def listar(
    reglas: Reglas,
    regla_id: Annotated[int | None, Query(description="Solo el historial de esta regla")] = None,
    limite: Annotated[int, Query(ge=1, le=500)] = 50,
) -> list[CompilacionResumen]:
    return [CompilacionResumen.desde(c) for c in reglas.compilaciones(regla_id, limite)]
