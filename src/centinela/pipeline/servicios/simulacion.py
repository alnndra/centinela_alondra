"""Servicio de simulación: evalúa las reglas activas sobre un lote sintético (RF13)."""

import uuid
from collections import Counter
from dataclasses import dataclass
from time import perf_counter
from typing import Any

from centinela.pipeline.servicios.estadistica import percentil
from centinela.pipeline.servicios.puertos import DecisionRegistro, UnidadDeTrabajo
from centinela.pipeline.servicios.reglas import ServicioReglas
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones

MAX_TRANSACCIONES = 100_000
ACCIONES = ("BLOQUEAR", "REVISAR", "PERMITIR")


@dataclass(frozen=True)
class ResumenSimulacion:
    simulacion_id: str
    n_transacciones: int
    semilla: int
    reglas_activas: int
    decisiones: dict[str, int]
    latencia_ms: dict[str, float]  # p50, p95, max por transacción
    fraude: dict[str, int]  # simulado, detectado (no PERMITIR), no_detectado, falsas_alarmas
    duracion_ms: float


class ServicioSimulacion:
    def __init__(self, uow: UnidadDeTrabajo, reglas: ServicioReglas) -> None:
        self._uow = uow
        self._reglas = reglas

    def simular(self, n_transacciones: int = 10_000, semilla: int = 42) -> ResumenSimulacion:
        if not 1 <= n_transacciones <= MAX_TRANSACCIONES:
            raise ValueError(f"n_transacciones debe estar entre 1 y {MAX_TRANSACCIONES}.")
        inicio = perf_counter()
        activo = self._reglas.programa_activo()
        evaluador = Evaluador(activo.programa)
        transacciones = generar_transacciones(n_transacciones, semilla)
        simulacion_id = uuid.uuid4().hex

        decisiones: list[DecisionRegistro] = []
        for tx in transacciones:
            t0 = perf_counter()
            decision = evaluador.decidir(tx)
            latencia = (perf_counter() - t0) * 1000
            decisiones.append(
                DecisionRegistro(
                    tx["tx_id"], activo.regla_id(decision.regla), decision.accion.value,
                    latencia, simulacion_id,
                )
            )  # fmt: skip

        self._uow.simulaciones.reemplazar_transacciones(transacciones)
        self._uow.simulaciones.guardar_decisiones(decisiones)
        self._uow.commit()

        latencias = [d.latencia_ms for d in decisiones]
        conteo = Counter(d.decision for d in decisiones)
        return ResumenSimulacion(
            simulacion_id=simulacion_id,
            n_transacciones=n_transacciones,
            semilla=semilla,
            reglas_activas=len(activo.programa.reglas),
            decisiones={accion: conteo.get(accion, 0) for accion in ACCIONES},
            latencia_ms={
                "p50": percentil(latencias, 50),
                "p95": percentil(latencias, 95),
                "max": max(latencias),
            },
            fraude=_matriz_fraude(transacciones, decisiones),
            duracion_ms=(perf_counter() - inicio) * 1000,
        )


def _matriz_fraude(
    transacciones: list[dict[str, Any]], decisiones: list[DecisionRegistro]
) -> dict[str, int]:
    pares = [
        (tx["es_fraude_simulado"], d.decision != "PERMITIR")
        for tx, d in zip(transacciones, decisiones, strict=True)
    ]
    return {
        "simulado": sum(1 for fraude, _ in pares if fraude),
        "detectado": sum(1 for fraude, marcada in pares if fraude and marcada),
        "no_detectado": sum(1 for fraude, marcada in pares if fraude and not marcada),
        "falsas_alarmas": sum(1 for fraude, marcada in pares if not fraude and marcada),
    }
