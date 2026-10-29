"""CRUD de reglas (RF12). DELETE es un borrado lógico (estado INACTIVA)."""

from fastapi import APIRouter, status

from centinela.api.deps import Reglas
from centinela.api.schemas import ReglaActualizar, ReglaCrear, ReglaSchema
from centinela.pipeline.servicios.puertos import EstadoRegla

router = APIRouter(prefix="/reglas", tags=["Reglas"])


@router.get("", summary="Lista las reglas (opcionalmente por estado)")
def listar(reglas: Reglas, estado: EstadoRegla | None = None) -> list[ReglaSchema]:
    return [ReglaSchema.model_validate(r) for r in reglas.listar(estado)]


@router.post("", status_code=status.HTTP_201_CREATED, summary="Crea y compila una regla")
def crear(datos: ReglaCrear, reglas: Reglas) -> ReglaSchema:
    regla = reglas.crear(datos.nombre, datos.codigo_fuente, datos.creado_por)
    return ReglaSchema.model_validate(regla)


@router.get("/{regla_id}", summary="Obtiene una regla")
def obtener(regla_id: int, reglas: Reglas) -> ReglaSchema:
    return ReglaSchema.model_validate(reglas.obtener(regla_id))


@router.put("/{regla_id}", summary="Edita una regla (nueva versión; hay que reactivarla)")
def actualizar(regla_id: int, datos: ReglaActualizar, reglas: Reglas) -> ReglaSchema:
    regla = reglas.actualizar(regla_id, datos.nombre, datos.codigo_fuente)
    return ReglaSchema.model_validate(regla)


@router.delete("/{regla_id}", summary="Desactiva una regla (borrado lógico)")
def desactivar(regla_id: int, reglas: Reglas) -> ReglaSchema:
    return ReglaSchema.model_validate(reglas.desactivar(regla_id))


@router.post(
    "/{regla_id}/activar",
    summary="Activa una regla",
    responses={409: {"description": "La última compilación de la regla tiene errores"}},
)
def activar(regla_id: int, reglas: Reglas) -> ReglaSchema:
    return ReglaSchema.model_validate(reglas.activar(regla_id))
