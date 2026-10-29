"""Implementaciones SQLAlchemy de los puertos de pipeline/servicios/puertos.py."""

from sqlalchemy.orm import Session

from centinela.infrastructure.db.repositories.reglas import (
    RepositorioCatalogoSql,
    RepositorioCompilacionesSql,
    RepositorioReglasSql,
)
from centinela.infrastructure.db.repositories.simulaciones import RepositorioSimulacionesSql


class UnidadDeTrabajoSql:
    """Una sesión, cuatro repositorios y un commit (cumple el Protocol UnidadDeTrabajo)."""

    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion
        self.catalogo = RepositorioCatalogoSql(sesion)
        self.reglas = RepositorioReglasSql(sesion)
        self.compilaciones = RepositorioCompilacionesSql(sesion)
        self.simulaciones = RepositorioSimulacionesSql(sesion)

    def commit(self) -> None:
        self.sesion.commit()

    def rollback(self) -> None:
        self.sesion.rollback()


__all__ = [
    "RepositorioCatalogoSql",
    "RepositorioCompilacionesSql",
    "RepositorioReglasSql",
    "RepositorioSimulacionesSql",
    "UnidadDeTrabajoSql",
]
