"""Percentiles para latencias (p50/p95) sin dependencias externas."""

from collections.abc import Sequence


def percentil(valores: Sequence[float], p: float) -> float:
    """Percentil ``p`` (0–100) con interpolación lineal; 0.0 si no hay valores."""
    if not valores:
        return 0.0
    ordenados = sorted(valores)
    posicion = (len(ordenados) - 1) * p / 100
    inferior = int(posicion)
    superior = min(inferior + 1, len(ordenados) - 1)
    fraccion = posicion - inferior
    return ordenados[inferior] + (ordenados[superior] - ordenados[inferior]) * fraccion
