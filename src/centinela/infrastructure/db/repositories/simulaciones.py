"""Repositorio de transacciones simuladas, decisiones y la vista de decisión."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import delete, func, insert, select, text
from sqlalchemy.orm import Session

from centinela.infrastructure.db.models import DecisionModelo, TransaccionModelo, ahora
from centinela.pipeline.servicios.puertos import DecisionRegistro

_COLUMNAS_TX = (
    "tx_id", "monto_tx", "promedio_30d", "moneda", "pais_origen", "canal", "hora_tx",
    "intentos_1h", "score_dispositivo", "es_tarjeta_nueva", "es_internacional",
    "es_fraude_simulado",
)  # fmt: skip
_LOTE = 2_000


def _lotes[T](filas: Sequence[T]) -> list[Sequence[T]]:
    return [filas[i : i + _LOTE] for i in range(0, len(filas), _LOTE)]


class RepositorioSimulacionesSql:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def reemplazar_transacciones(self, transacciones: Sequence[dict[str, Any]]) -> None:
        """El lote sintético vigente es uno solo: se borran el anterior y sus decisiones."""
        self._sesion.execute(delete(DecisionModelo))
        self._sesion.execute(delete(TransaccionModelo))
        momento = ahora()
        filas = [{**{c: tx[c] for c in _COLUMNAS_TX}, "creado_en": momento} for tx in transacciones]
        for lote in _lotes(filas):
            self._sesion.execute(insert(TransaccionModelo), list(lote))

    def guardar_decisiones(self, decisiones: Sequence[DecisionRegistro]) -> None:
        momento = ahora()
        filas = [
            {
                "tx_id": d.tx_id,
                "regla_id": d.regla_id,
                "decision": d.decision,
                "latencia_ms": d.latencia_ms,
                "simulacion_id": d.simulacion_id,
                "creado_en": momento,
            }
            for d in decisiones
        ]
        for lote in _lotes(filas):
            self._sesion.execute(insert(DecisionModelo), list(lote))

    def ultima_simulacion(self) -> str | None:
        return self._sesion.scalar(
            select(DecisionModelo.simulacion_id).order_by(DecisionModelo.id.desc()).limit(1)
        )

    def conteo_decisiones(self, simulacion_id: str) -> dict[str, int]:
        filas = self._sesion.execute(
            select(DecisionModelo.decision, func.count())
            .where(DecisionModelo.simulacion_id == simulacion_id)
            .group_by(DecisionModelo.decision)
        )
        return {decision: int(cantidad) for decision, cantidad in filas}

    def fecha_simulacion(self, simulacion_id: str) -> datetime | None:
        """Momento en que se guardaron las decisiones de la simulación (UTC)."""
        return self._sesion.scalar(
            select(func.min(DecisionModelo.creado_en)).where(
                DecisionModelo.simulacion_id == simulacion_id
            )
        )

    def publicar_vista(self, sql: str) -> bool:
        """Crea o reemplaza dsl.v_decision_antifraude. Solo SQL Server tiene el esquema dsl."""
        if self._sesion.get_bind().dialect.name != "mssql":
            return False
        self._sesion.execute(text(sql))
        return True
