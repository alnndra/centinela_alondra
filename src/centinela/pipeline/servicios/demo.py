"""Datos de demostración: reglas activas y una simulación para un entorno vacío."""

from centinela.pipeline.servicios.reglas import ServicioReglas
from centinela.pipeline.servicios.simulacion import ResumenSimulacion, ServicioSimulacion

# (nombre en el sistema, código en el DSL)
REGLAS_DEMO: tuple[tuple[str, str], ...] = (
    (
        "Monto atipico extranjero",
        "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
        "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n",
    ),
    (
        "Intentos o dispositivo riesgoso",
        "SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR",
    ),
    (
        "Tarjeta nueva en canal digital",
        "SI CANAL EN ['WEB', 'APP'] Y ES_TARJETA_NUEVA == VERDADERO Y MONTO_TX > 1500 "
        "ENTONCES REVISAR",
    ),
    (
        "Madrugada internacional",
        "REGLA 'Madrugada internacional' PRIORIDAD 2:\n"
        "SI HORA_TX < 5 Y ES_INTERNACIONAL == VERDADERO ENTONCES REVISAR",
    ),
    (
        "Dolares de alto monto",
        "SI MONEDA == 'USD' Y MONTO_TX >= 10000 ENTONCES REVISAR",
    ),
)


def sembrar_demo(
    reglas: ServicioReglas,
    simulacion: ServicioSimulacion,
    n_transacciones: int = 10_000,
    semilla: int = 42,
) -> ResumenSimulacion | None:
    """Carga las reglas de demostración y simula sobre ellas.

    Solo actúa si la base no tiene reglas ni compilaciones: nunca duplica ni pisa lo que
    alguien haya creado. Devuelve el resumen de la simulación, o None si no hizo nada."""
    if reglas.listar() or reglas.compilaciones(limite=1):
        return None
    for nombre, codigo in REGLAS_DEMO:
        regla = reglas.crear(nombre, codigo)
        assert regla.id is not None
        reglas.activar(regla.id)
    return simulacion.simular(n_transacciones, semilla)
