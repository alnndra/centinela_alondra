"""Dependencias de FastAPI: sesión por solicitud y servicios ya ensamblados."""

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session, sessionmaker

from centinela.config import obtener_configuracion
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import crear_motor, fabrica_sesiones
from centinela.infrastructure.reporting.pdf_report import generar_pdf
from centinela.pipeline.servicios.metricas import ServicioMetricas
from centinela.pipeline.servicios.reglas import ServicioReglas
from centinela.pipeline.servicios.reportes import ServicioReportes
from centinela.pipeline.servicios.simulacion import ServicioSimulacion
from centinela.semantic.symbol_table import TablaSimbolos


@lru_cache
def _fabrica() -> sessionmaker[Session]:
    return fabrica_sesiones(crear_motor(obtener_configuracion().url_bd))


def obtener_uow() -> Iterator[UnidadDeTrabajoSql]:
    with _fabrica()() as sesion:
        uow = UnidadDeTrabajoSql(sesion)
        try:
            yield uow
        except Exception:
            sesion.rollback()
            raise


Uow = Annotated[UnidadDeTrabajoSql, Depends(obtener_uow)]


def obtener_servicio_reglas(uow: Uow) -> ServicioReglas:
    """La tabla de símbolos sale del catálogo guardado en la base de datos."""
    return ServicioReglas(uow, crear_compilador(TablaSimbolos(uow.catalogo.campos())))


Reglas = Annotated[ServicioReglas, Depends(obtener_servicio_reglas)]


def obtener_servicio_simulacion(uow: Uow, reglas: Reglas) -> ServicioSimulacion:
    return ServicioSimulacion(uow, reglas)


def obtener_servicio_metricas(uow: Uow) -> ServicioMetricas:
    return ServicioMetricas(uow)


Simulacion = Annotated[ServicioSimulacion, Depends(obtener_servicio_simulacion)]
Metricas = Annotated[ServicioMetricas, Depends(obtener_servicio_metricas)]


def obtener_servicio_reportes(uow: Uow, reglas: Reglas) -> ServicioReportes:
    return ServicioReportes(uow, reglas, generar_pdf)


Reportes = Annotated[ServicioReportes, Depends(obtener_servicio_reportes)]
