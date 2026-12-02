"""Diagramas de autómatas: AFND y AFD lado a lado (SVG) y sus datos para la interfaz."""

from typing import Any

from centinela.domain.automata import EPSILON, ERROR, Automata, DefinicionAutomata
from centinela.infrastructure.visualization.dot import ConstructorDot
from centinela.infrastructure.visualization.render import (
    COLOR_ERROR,
    COLOR_ERROR_FONDO,
    COLOR_NO_TERMINAL,
    COLOR_SALIDA,
    a_svg,
)

PARTES = ("ambos", "afnd", "afd")


def _aristas_agrupadas(automata: Automata) -> dict[tuple[str, str], list[str]]:
    """Una arista por par (origen, destino) con todas sus etiquetas apiladas."""
    etiquetas = {c.nombre: c.etiqueta for c in automata.clases}
    grupos: dict[tuple[str, str], list[str]] = {}
    for t in automata.transiciones:
        etiqueta = EPSILON if t.simbolo == EPSILON else etiquetas[t.simbolo]
        grupos.setdefault((t.origen, t.destino), []).append(etiqueta)
    return grupos


def _dibujar(g: ConstructorDot, automata: Automata, prefijo: str) -> None:
    ids = {estado: f"{prefijo}_{estado}" for estado in automata.estados}
    for estado, id_ in ids.items():
        if estado == ERROR:
            g.nodo(
                f"{estado}\n(error)", relleno=COLOR_ERROR_FONDO, forma="circle",
                estilo="filled,dashed", id_=id_, color=COLOR_ERROR,
            )  # fmt: skip
        elif estado in automata.aceptacion:
            g.nodo(estado, relleno=COLOR_SALIDA, forma="doublecircle", estilo="filled", id_=id_)
        else:
            g.nodo(estado, relleno=COLOR_NO_TERMINAL, forma="circle", estilo="filled", id_=id_)
    inicio = g.nodo("", relleno="white", forma="point", estilo="filled", id_=f"{prefijo}_inicio")
    g.arista(inicio, ids[automata.inicial])
    for (origen, destino), etiquetas in _aristas_agrupadas(automata).items():
        g.arista(ids[origen], ids[destino], "\n".join(etiquetas))


def dot_automata(definicion: DefinicionAutomata, parte: str = "ambos") -> str:
    """DOT con el AFND y el AFD en dos recuadros, o solo uno de ellos."""
    if parte not in PARTES:
        raise ValueError(f"Parte desconocida '{parte}'. Use: {', '.join(PARTES)}")
    g = ConstructorDot(
        rankdir="LR", labelloc="t", label=f"{definicion.nombre}   ER: {definicion.er}"
    )
    if definicion.afnd is not None and parte in ("ambos", "afnd"):
        g.abrir_cluster("afnd", "AFND")
        _dibujar(g, definicion.afnd, "afnd")
        g.cerrar_cluster()
    if parte in ("ambos", "afd") or definicion.afnd is None:
        g.abrir_cluster("afd", "AFD")
        _dibujar(g, definicion.afd, "afd")
        g.cerrar_cluster()
    return g.texto()


def svg_automata(definicion: DefinicionAutomata, parte: str = "ambos") -> str:
    return a_svg(dot_automata(definicion, parte))


def _datos_automata(automata: Automata) -> dict[str, Any]:
    return {
        "tipo": automata.tipo,
        "estados": list(automata.estados),
        "inicial": automata.inicial,
        "aceptacion": sorted(automata.aceptacion),
        "clases": [{"nombre": c.nombre, "etiqueta": c.etiqueta} for c in automata.clases],
        "transiciones": [
            {"origen": t.origen, "simbolo": t.simbolo, "destino": t.destino}
            for t in automata.transiciones
        ],
    }


def _tabla_afnd(afnd: Automata) -> dict[str, Any]:
    """Tabla de transiciones del AFND: cada celda es un conjunto de estados (vacío = —)."""
    usa_epsilon = any(t.simbolo == EPSILON for t in afnd.transiciones)
    columnas = [{"nombre": c.nombre, "etiqueta": c.etiqueta} for c in afnd.clases]
    if usa_epsilon:
        columnas.append({"nombre": EPSILON, "etiqueta": EPSILON})
    filas = []
    for estado in afnd.estados:
        destinos = []
        for columna in columnas:
            conjunto = afnd.destinos(estado, columna["nombre"])
            orden = sorted(conjunto, key=lambda e: int(e[1:]) if e[1:].isdigit() else -1)
            destinos.append("{" + ", ".join(orden) + "}" if conjunto else None)
        filas.append(
            {
                "estado": estado,
                "tipo": afnd.tipo_estado(estado),
                "inicial": estado == afnd.inicial,
                "aceptacion": estado in afnd.aceptacion,
                "destinos": destinos,
            }
        )
    return {"columnas": columnas, "filas": filas}


def datos_automata(definicion: DefinicionAutomata) -> dict[str, Any]:
    """Todo lo que necesita el AutomataPanel: ER, AFND y AFD con sus tablas de transiciones."""
    afd = definicion.afd
    tabla = afd.tabla_transicion()
    return {
        "id": definicion.id,
        "nombre": definicion.nombre,
        "er": definicion.er,
        "token": definicion.token,
        "afnd": _datos_automata(definicion.afnd) if definicion.afnd is not None else None,
        "tabla_afnd": _tabla_afnd(definicion.afnd) if definicion.afnd is not None else None,
        "afd": _datos_automata(afd),
        "tabla_delta": {
            "columnas": [{"nombre": c.nombre, "etiqueta": c.etiqueta} for c in afd.clases],
            "filas": [
                {
                    "estado": estado,
                    "tipo": afd.tipo_estado(estado),
                    "inicial": estado == afd.inicial,
                    "aceptacion": estado in afd.aceptacion,
                    "destinos": list(destinos),
                }
                for estado, destinos in tabla.filas.items()
            ],
        },
    }
