"""Diagramas de autómatas: AFND y AFD lado a lado (SVG) y sus datos para la interfaz."""

from typing import Any

from centinela.domain.automata import (
    EPSILON,
    ERROR,
    Automata,
    ClaseSimbolo,
    DefinicionAutomata,
)
from centinela.infrastructure.visualization.dot import ConstructorDot
from centinela.infrastructure.visualization.render import (
    COLOR_NO_TERMINAL,
    a_svg,
)

PARTES = ("ambos", "afnd", "afd")
COLOR_INICIAL = "#A9D18E"  # estado inicial en verde, como en los ejemplos del curso


def _simbolo(automata: Automata, simbolo: str) -> str:
    """Rótulo de una transición: los símbolos de la clase («0-9», «A-Z, _») o ε."""
    if simbolo == EPSILON:
        return EPSILON
    return next(c.simbolos for c in automata.clases if c.nombre == simbolo)


def _aristas_agrupadas(automata: Automata) -> dict[tuple[str, str], list[str]]:
    """Una arista por par (origen, destino) con todos sus símbolos; sin las que van a qe."""
    grupos: dict[tuple[str, str], list[str]] = {}
    for t in automata.transiciones:
        if ERROR in (t.origen, t.destino):
            continue
        grupos.setdefault((t.origen, t.destino), []).append(_simbolo(automata, t.simbolo))
    return grupos


def _dibujar(g: ConstructorDot, automata: Automata, prefijo: str) -> None:
    """El estado de error qe no se dibuja: queda implícito y aparece solo en la tabla."""
    ids = {e: f"{prefijo}_{e}" for e in automata.estados if e != ERROR}
    for estado, id_ in ids.items():
        relleno = COLOR_INICIAL if estado == automata.inicial else COLOR_NO_TERMINAL
        forma = "doublecircle" if estado in automata.aceptacion else "circle"
        g.nodo(estado, relleno=relleno, forma=forma, estilo="filled", id_=id_)
    inicio = g.nodo(
        "Inicio", relleno="white", forma="plaintext", estilo="", id_=f"{prefijo}_inicio"
    )
    g.arista(inicio, ids[automata.inicial])
    for (origen, destino), simbolos in _aristas_agrupadas(automata).items():
        g.arista(ids[origen], ids[destino], ", ".join(simbolos))


def dot_automata(definicion: DefinicionAutomata, parte: str = "ambos") -> str:
    """DOT con el AFND y el AFD en dos recuadros, o solo uno de ellos."""
    if parte not in PARTES:
        raise ValueError(f"Parte desconocida '{parte}'. Use: {', '.join(PARTES)}")
    g = ConstructorDot(
        rankdir="LR", labelloc="t", label=f"{definicion.nombre}   ER: {definicion.er}"
    )
    # Con rankdir=LR Graphviz apila los recuadros en orden inverso: se declara primero el AFD
    # para que el AFND quede arriba y se lea AFND → AFD.
    if parte in ("ambos", "afd") or definicion.afnd is None:
        g.abrir_cluster("afd", "AFD")
        _dibujar(g, definicion.afd, "afd")
        g.cerrar_cluster()
    if definicion.afnd is not None and parte in ("ambos", "afnd"):
        g.abrir_cluster("afnd", "AFND")
        _dibujar(g, definicion.afnd, "afnd")
        g.cerrar_cluster()
    return g.texto()


def svg_automata(definicion: DefinicionAutomata, parte: str = "ambos") -> str:
    return a_svg(dot_automata(definicion, parte))


def _clase(c: ClaseSimbolo) -> dict[str, str]:
    return {"nombre": c.nombre, "etiqueta": c.etiqueta, "simbolos": c.simbolos}


def _orden(estado: str) -> int:
    return int(estado[1:]) if estado[1:].isdigit() else 10**6


def _lista_delta(automata: Automata) -> list[str]:
    """δ escrita como función: «δ(q0, 0-9) = q1» (AFD) o «δ(q0, ε) = {q1, q2}» (AFND)."""
    destinos: dict[tuple[str, str], set[str]] = {}
    for t in automata.transiciones:
        if ERROR not in (t.origen, t.destino):
            destinos.setdefault((t.origen, t.simbolo), set()).add(t.destino)
    lineas = []
    for (origen, simbolo), conjunto in destinos.items():
        orden = sorted(conjunto, key=_orden)
        valor = orden[0] if automata.tipo == "AFD" else "{" + ", ".join(orden) + "}"
        lineas.append(f"δ({origen}, {_simbolo(automata, simbolo)}) = {valor}")
    return lineas


def _sigma(automata: Automata) -> list[str]:
    """Σ: los símbolos de cada clase; «otro» solo si alguna transición dibujada lo usa."""
    usados = {t.simbolo for t in automata.transiciones if ERROR not in (t.origen, t.destino)}
    return [c.simbolos for c in automata.clases if not c.resto or c.nombre in usados]


def _datos_automata(automata: Automata) -> dict[str, Any]:
    return {
        "tipo": automata.tipo,
        "estados": list(automata.estados),
        "inicial": automata.inicial,
        "aceptacion": sorted(automata.aceptacion),
        "clases": [_clase(c) for c in automata.clases],
        "transiciones": [
            {"origen": t.origen, "simbolo": t.simbolo, "destino": t.destino}
            for t in automata.transiciones
        ],
        # ficha del autómata (Q, Σ y δ como en el curso); qe no se dibuja
        "Q": [e for e in automata.estados if e != ERROR],
        "sigma": _sigma(automata),
        "delta": _lista_delta(automata),
        "con_estado_error": ERROR in automata.estados,
    }


def _tabla_afnd(afnd: Automata) -> dict[str, Any]:
    """Tabla de transiciones del AFND: cada celda es un conjunto de estados (vacío = —)."""
    usa_epsilon = any(t.simbolo == EPSILON for t in afnd.transiciones)
    columnas = [_clase(c) for c in afnd.clases]
    if usa_epsilon:
        columnas.append({"nombre": EPSILON, "etiqueta": EPSILON, "simbolos": EPSILON})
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
        "acepta": definicion.acepta,
        "afnd": _datos_automata(definicion.afnd) if definicion.afnd is not None else None,
        "tabla_afnd": _tabla_afnd(definicion.afnd) if definicion.afnd is not None else None,
        "afd": _datos_automata(afd),
        "tabla_delta": {
            "columnas": [_clase(c) for c in afd.clases],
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
