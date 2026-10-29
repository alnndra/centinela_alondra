"""Orden de evaluación de las reglas (§7.1). La definición vive en el dominio: la comparten
los traductores y el evaluador, que son capas hermanas."""

from centinela.domain.orden import ordenar_reglas

__all__ = ["ordenar_reglas"]
