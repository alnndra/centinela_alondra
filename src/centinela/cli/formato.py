"""Presentación en texto plano de tokens, diagnósticos y autómatas para la CLI."""

from collections.abc import Sequence

from centinela.domain.automata import Automata, DefinicionAutomata, ResultadoSimulacion
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import TokenInfo

# En el TF v1 las palabras reservadas eran una sola categoría (PALABRA_CLAVE).
_CATEGORIA_V1 = {"SI", "ENTONCES", "BLOQUEAR", "PERMITIR", "REVISAR"}
_SIN_TRANSICION = "—"


def _tabla(encabezados: Sequence[str], filas: Sequence[Sequence[str]]) -> str:
    anchos = [max(len(x) for x in columna) for columna in zip(encabezados, *filas, strict=True)]

    def linea(celdas: Sequence[str]) -> str:
        return "  ".join(c.ljust(a) for c, a in zip(celdas, anchos, strict=True)).rstrip()

    return "\n".join([linea(encabezados), linea(["-" * a for a in anchos]), *map(linea, filas)])


def tabla_tokens(tokens: Sequence[TokenInfo]) -> str:
    filas = [
        [
            str(t.indice),
            t.lexema,
            t.token,
            str(t.linea),
            str(t.columna),
            "PALABRA_CLAVE" if t.token in _CATEGORIA_V1 else "",
        ]
        for t in tokens
    ]
    return _tabla(["#", "Lexema", "Token", "Línea", "Col", "Categoría v1"], filas)


def linea_diagnostico(d: Diagnostico) -> str:
    marca = "" if d.es_error else "(advertencia) "
    return f"[{d.codigo}] {marca}{d.formato()}"


def _nombre_estado(automata: Automata, estado: str) -> str:
    inicio = "→" if estado == automata.inicial else ""
    fin = "*" if estado in automata.aceptacion else ""
    return f"{inicio}{estado}{fin}"


def _tipo_estado(automata: Automata, estado: str) -> str:
    if estado == automata.inicial and estado in automata.aceptacion:
        return "Inicial, aceptación"
    if estado == automata.inicial:
        return "Inicial"
    if estado in automata.aceptacion:
        return "Aceptación"
    return "Error" if estado == "qe" else "Intermedio"


def _resumen(automata: Automata) -> str:
    aceptacion = ", ".join(sorted(automata.aceptacion))
    return (
        f"{automata.tipo}  estados: {', '.join(automata.estados)} | inicial: {automata.inicial}"
        f" | aceptación: {{{aceptacion}}}"
    )


def tabla_delta(afd: Automata) -> str:
    tabla = afd.tabla_transicion()
    etiquetas = {c.nombre: c.etiqueta for c in afd.clases}
    filas = [
        [
            _nombre_estado(afd, estado),
            *[destino or _SIN_TRANSICION for destino in destinos],
            _tipo_estado(afd, estado),
        ]
        for estado, destinos in tabla.filas.items()
    ]
    encabezados = ["δ", *[etiquetas[c] for c in tabla.columnas], "Tipo de estado"]
    return _tabla(encabezados, filas)


def describir_automata(definicion: DefinicionAutomata) -> str:
    partes = [f"{definicion.nombre}   ER: {definicion.er}"]
    if definicion.afnd is not None:
        partes.append("")
        partes.append(_resumen(definicion.afnd))
        partes += [
            f"  {t.origen} --{t.simbolo}--> {t.destino}" for t in definicion.afnd.transiciones
        ]
    partes += [
        "",
        _resumen(definicion.afd),
        "",
        "Tabla de transición δ(q, σ):",
        tabla_delta(definicion.afd),
    ]
    return "\n".join(partes)


def describir_simulacion(afd: Automata, resultado: ResultadoSimulacion) -> str:
    etiquetas = {c.nombre: c.etiqueta for c in afd.clases}
    partes = [f"Simulación de {resultado.cadena!r}:"]
    for paso in resultado.pasos:
        destino = paso.hacia or _SIN_TRANSICION
        partes.append(f"  {paso.desde} --{paso.caracter!r} [{etiquetas[paso.clase]}]--> {destino}")
    veredicto = "ACEPTADA" if resultado.aceptada else "RECHAZADA"
    partes.append(f"{veredicto}: {resultado.motivo}")
    return "\n".join(partes)
