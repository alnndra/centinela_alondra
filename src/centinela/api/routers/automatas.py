"""Autómatas de la pestaña Léxico: datos, SVG y simulación de cadenas."""

from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from centinela.api.schemas import AutomataResumen, SimulacionCadena, SimularPeticion
from centinela.domain.automata import AUTOMATAS, DefinicionAutomata
from centinela.infrastructure.visualization import datos_automata, svg_automata

router = APIRouter(prefix="/automatas", tags=["Proceso interno"])
SVG = "image/svg+xml"


def _definicion(automata_id: str) -> DefinicionAutomata:
    if automata_id not in AUTOMATAS:
        raise HTTPException(404, f"No existe el autómata '{automata_id}'.")
    return AUTOMATAS[automata_id]


@router.get("", summary="Lista los autómatas disponibles")
def listar() -> list[AutomataResumen]:
    return [
        AutomataResumen(
            id=d.id, nombre=d.nombre, er=d.er, tiene_afnd=d.afnd is not None, token=d.token
        )
        for d in AUTOMATAS.values()
    ]


@router.get(
    "/{automata_id}",
    summary="AFND, AFD y tabla de transiciones (JSON) o diagrama (SVG)",
    response_model=None,
    responses={200: {"content": {"application/json": {}, SVG: {}}}},
)
def obtener(
    automata_id: str,
    formato: Literal["json", "svg"] = "json",
    parte: Literal["ambos", "afnd", "afd"] = "ambos",
) -> dict[str, Any] | Response:
    definicion = _definicion(automata_id)
    if formato == "svg":
        return Response(svg_automata(definicion, parte), media_type=SVG)
    return datos_automata(definicion)


@router.post("/{automata_id}/simular", summary="Recorre una cadena paso a paso en el AFD")
def simular(automata_id: str, peticion: SimularPeticion) -> SimulacionCadena:
    resultado = _definicion(automata_id).afd.simular(peticion.cadena)
    return SimulacionCadena.model_validate(resultado, from_attributes=True)
