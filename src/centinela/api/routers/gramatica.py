"""G = (V, T, P, S)."""

from typing import Any

from fastapi import APIRouter

from centinela.infrastructure.visualization import GRAMATICA

router = APIRouter(prefix="/gramatica", tags=["Proceso interno"])


@router.get("", summary="Gramática libre de contexto G = (V, T, P, S)")
def obtener() -> dict[str, Any]:
    return {**GRAMATICA.a_dict(), "texto": GRAMATICA.a_texto()}
