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
TAM_MUESTRA = 20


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
    # hasta TAM_MUESTRA transacciones: la mitad marcadas por alguna regla y el resto permitidas
    muestra: list[dict[str, Any]]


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
        nombres: dict[int, str | None] = {}  # regla_id -> nombre declarado en el DSL
        for tx in transacciones:
            t0 = perf_counter()
            decision = evaluador.decidir(tx)
            latencia = (perf_counter() - t0) * 1000
            regla_id = activo.regla_id(decision.regla)
            if regla_id is not None and decision.regla is not None:
                nombres[regla_id] = decision.regla.nombre
            decisiones.append(
                DecisionRegistro(
                    tx["tx_id"], regla_id, decision.accion.value, latencia, simulacion_id
                )
            )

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
            muestra=_muestra(transacciones, decisiones, nombres),
        )


def _muestra(
    transacciones: list[dict[str, Any]],
    decisiones: list[DecisionRegistro],
    nombres: dict[int, str | None],
) -> list[dict[str, Any]]:
    pares = list(zip(transacciones, decisiones, strict=True))
    marcadas = [p for p in pares if p[1].decision != "PERMITIR"][: TAM_MUESTRA // 2]
    permitidas = [p for p in pares if p[1].decision == "PERMITIR"]
    elegidas = marcadas + permitidas[: TAM_MUESTRA - len(marcadas)]
    return [
        {
            **tx,
            "decision": d.decision,
            "regla_id": d.regla_id,
            "regla": nombres.get(d.regla_id) if d.regla_id is not None else None,
        }
        for tx, d in sorted(elegidas, key=lambda p: p[0]["tx_id"])
    ]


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
