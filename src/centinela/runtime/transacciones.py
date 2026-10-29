"""Transacciones sintéticas reproducibles para la simulación y las pruebas de equivalencia.

Los importes son enteros (soles): así T-SQL (DECIMAL), Python y el evaluador comparan sin
diferencias de redondeo, y se incluyen a propósito valores justo en los umbrales de las reglas.
"""

import random
from typing import Any

_PAISES = (
    ("PE", 62),
    ("US", 6),
    ("CO", 5),
    ("BR", 5),
    ("MX", 4),
    ("VE", 6),
    ("NG", 5),
    ("ALTO_RIESGO", 7),
)
_CANALES = ("WEB", "APP", "POS", "QR")
_UMBRALES = (100, 1500, 5000)  # los usan las reglas del TF; sirven para probar los bordes
_FRACCION_BORDE = 0.06


def _importe(rng: random.Random, promedio: int) -> int:
    sorteo = rng.random()
    if sorteo < _FRACCION_BORDE / 3:
        return promedio * 3  # justo en el límite de «MONTO_TX > PROMEDIO_30D * 3»
    if sorteo < _FRACCION_BORDE * 2 / 3:
        return promedio * 5
    if sorteo < _FRACCION_BORDE:
        return rng.choice(_UMBRALES)
    return int(promedio * rng.uniform(0.1, 7.0)) + 1


def generar_transacciones(n: int, semilla: int = 42) -> list[dict[str, Any]]:
    """``n`` transacciones con las columnas de ``dbo.transaccion``; misma semilla, mismo lote."""
    rng = random.Random(semilla)
    paises, pesos = zip(*_PAISES, strict=True)
    transacciones: list[dict[str, Any]] = []
    for tx_id in range(1, n + 1):
        promedio = rng.randint(20, 900)
        monto = _importe(rng, promedio)
        pais = rng.choices(paises, pesos)[0]
        score = rng.randint(0, 100)
        intentos = rng.choices(range(9), (40, 25, 15, 8, 5, 3, 2, 1, 1))[0]
        sospechosa = monto > promedio * 3 and pais != "PE"
        transacciones.append(
            {
                "tx_id": tx_id,
                "monto_tx": monto,
                "promedio_30d": promedio,
                "moneda": "PEN" if rng.random() < 0.85 else "USD",
                "pais_origen": pais,
                "canal": rng.choice(_CANALES),
                "hora_tx": rng.randint(0, 23),
                "intentos_1h": intentos,
                "score_dispositivo": score,
                "es_tarjeta_nueva": rng.random() < 0.10,
                "es_internacional": pais != "PE" and rng.random() < 0.9,
                "es_fraude_simulado": rng.random() < (0.35 if sospechosa else 0.01),
            }
        )
    return transacciones
