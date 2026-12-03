"""Visualización: derivación (§9.2), gramática G, autómatas y árboles en SVG."""

import html
import itertools
import json
import re
import shutil
from pathlib import Path

import pytest

from centinela.domain.automata import AUTOMATAS, DefinicionAutomata
from centinela.domain.resultado import NodoArbol
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.generated.AntifraudeLexer import AntifraudeLexer
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.infrastructure import composicion
from centinela.infrastructure.visualization import (
    GRAMATICA,
    GraphvizNoDisponibleError,
    datos_automata,
    derivar,
    render,
    svg_arbol_semantico,
    svg_arbol_sintactico,
    svg_automata,
)
from centinela.infrastructure.visualization.arboles import dot_arbol_semantico, dot_arbol_sintactico
from centinela.infrastructure.visualization.automatas import dot_automata
from centinela.infrastructure.visualization.derivacion import a_bnf
from centinela.semantic.analyzer import analizar

RAIZ = Path(__file__).resolve().parents[2]
GOLDEN = RAIZ / "tests" / "golden"
CORPUS = RAIZ / "tests" / "corpus"

REFERENCIA = (RAIZ / "ejemplos" / "referencia.cnl").read_text(encoding="utf-8")
DERIVACION = "SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR"


def _arbol(codigo: str) -> NodoArbol:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert sintactico.arbol is not None, codigo
    return sintactico.arbol


def _hojas(nodo: NodoArbol) -> list[str]:
    return [nodo.nombre] if nodo.lexema is not None else [x for h in nodo.hijos for x in _hojas(h)]


@pytest.fixture(scope="module")
def graphviz_disponible() -> None:
    try:
        render.asegurar_graphviz()
    except GraphvizNoDisponibleError:
        pytest.skip("Graphviz no está instalado")


# ---------------------------------------------------------------- derivación (§9.2)
def test_derivacion_identica_a_la_del_tf() -> None:
    esperado = (GOLDEN / "derivacion.golden").read_text(encoding="utf-8").splitlines()
    assert derivar(_arbol(DERIVACION)) == esperado


def _aplica_una_produccion(antes: list[str], despues: list[str]) -> bool:
    """¿``despues`` sale de ``antes`` reemplazando su no terminal más a la izquierda?"""
    for i, simbolo in enumerate(antes):
        if simbolo in GRAMATICA.P:
            return any(
                despues == antes[:i] + list(alternativa) + antes[i + 1 :]
                for alternativa in GRAMATICA.P[simbolo]
            )
    return False


REGLAS_A_DERIVAR = {
    "referencia": REFERENCIA,
    "cabecera sin prioridad": "REGLA 'x': SI MONTO_TX > 1 ENTONCES PERMITIR",
    "o encadenado": "SI A > 1 O B > 2 O C > 3 ENTONCES REVISAR",
    "y encadenado": "SI A > 1 Y B > 2 Y C > 3 ENTONCES REVISAR",
    "precedencia": "SI A > 1 O B > 2 Y C > 3 ENTONCES REVISAR",
    "resta encadenada": "SI 1 - 2 - 3 > 0 ENTONCES REVISAR",
    "mezcla aritmetica": "SI (1 + 2) * 3 - 4 / 5 > 0 ENTONCES REVISAR",
    "negacion y parentesis": "SI NO (A > 1 O NO B > 2) ENTONCES BLOQUEAR",
    "lista de tres": "SI CANAL EN ['WEB', 'APP', 'QR'] ENTONCES REVISAR",
    "lista de uno": "SI CANAL EN ['WEB'] ENTONCES REVISAR",
    "dos reglas": "SI A > 1 ENTONCES BLOQUEAR\nSI B > 2 ENTONCES PERMITIR",
}


@pytest.mark.parametrize("nombre", REGLAS_A_DERIVAR)
def test_cada_paso_aplica_una_produccion_de_g(nombre: str) -> None:
    arbol = _arbol(REGLAS_A_DERIVAR[nombre])
    pasos = derivar(arbol)
    formas = [p.split("⇒ ", 1)[1].split() for p in pasos]
    assert pasos[0] == "PROGRAMA ⇒ REGLA"
    assert all(p.startswith("⇒ ") for p in pasos[1:])
    for antes, despues in itertools.pairwise(formas):
        assert _aplica_una_produccion(antes, despues), (antes, despues)
    regla = next(h for h in arbol.hijos if h.nombre == "REGLA")
    assert formas[-1] == _hojas(regla)  # termina en puros tokens, los de la primera regla
    assert all(s not in GRAMATICA.P for s in formas[-1])


@pytest.mark.parametrize("archivo", sorted(CORPUS.glob("validas/*.cnl")), ids=lambda p: p.stem)
def test_derivacion_del_corpus_valido(archivo: Path) -> None:
    arbol = _arbol(archivo.read_text(encoding="utf-8"))
    formas = [p.split("⇒ ", 1)[1].split() for p in derivar(arbol)]
    assert all(_aplica_una_produccion(a, d) for a, d in itertools.pairwise(formas))


def test_la_asociatividad_izquierda_se_ve_en_la_derivacion() -> None:
    pasos = derivar(_arbol("SI A > 1 O B > 2 O C > 3 ENTONCES REVISAR"))
    # CONDICION ⇒ CONDICION OP_OR TERMINO_LOGICO ⇒ CONDICION OP_OR … OP_OR TERMINO_LOGICO
    assert "⇒ SI CONDICION ENTONCES ACCION" in pasos
    assert "⇒ SI CONDICION OP_OR TERMINO_LOGICO ENTONCES ACCION" in pasos
    assert "⇒ SI CONDICION OP_OR TERMINO_LOGICO OP_OR TERMINO_LOGICO ENTONCES ACCION" in pasos
    assert pasos.index("⇒ SI CONDICION OP_OR TERMINO_LOGICO ENTONCES ACCION") < pasos.index(
        "⇒ SI CONDICION OP_OR TERMINO_LOGICO OP_OR TERMINO_LOGICO ENTONCES ACCION"
    )


def test_la_lista_deriva_por_valores() -> None:
    pasos = derivar(_arbol("SI CANAL EN ['WEB', 'APP'] ENTONCES REVISAR"))
    assert any("COR_IZQ VALORES COR_DER" in p for p in pasos)
    assert any("COR_IZQ VALORES COMA VALOR COR_DER" in p for p in pasos)


def test_solo_se_deriva_la_primera_regla() -> None:
    pasos = derivar(_arbol(REGLAS_A_DERIVAR["dos reglas"]))
    assert pasos[-1].endswith("ENTONCES BLOQUEAR")
    assert not any("PERMITIR" in p for p in pasos)


def test_sin_regla_no_hay_derivacion() -> None:
    assert derivar(NodoArbol("PROGRAMA")) == []


def test_a_bnf_no_modifica_el_arbol_original() -> None:
    arbol = _arbol("SI A > 1 O B > 2 ENTONCES REVISAR")
    antes = _hojas(arbol)
    a_bnf(arbol)
    assert _hojas(arbol) == antes


def test_el_compilador_completo_trae_la_derivacion() -> None:
    resultado = composicion.crear_compilador().compilar(DERIVACION)
    esperado = (GOLDEN / "derivacion.golden").read_text(encoding="utf-8").splitlines()
    assert resultado.derivacion == esperado


# ---------------------------------------------------------------- gramática G = (V, T, P, S)
def test_g_coincide_con_el_tf() -> None:
    assert GRAMATICA.S == "PROGRAMA"
    assert len(GRAMATICA.V) == 14
    assert len(GRAMATICA.T) == 24
    assert tuple(GRAMATICA.P) == GRAMATICA.V  # una producción por variable, en el orden del TF


def test_los_terminales_son_los_tokens_del_lexer_generado() -> None:
    ignorados = {"COMENTARIO", "ESPACIO", "ERROR_LEXICO", "<INVALID>"}
    tokens = tuple(n for n in AntifraudeLexer.symbolicNames if n not in ignorados)
    assert tokens == GRAMATICA.T


def test_todos_los_simbolos_de_p_son_de_v_o_de_t() -> None:
    conocidos = set(GRAMATICA.V) | set(GRAMATICA.T)
    usados = {s for alts in GRAMATICA.P.values() for alt in alts for s in alt}
    assert usados <= conocidos
    assert set(GRAMATICA.T) <= usados  # no sobra ningún token


@pytest.mark.parametrize(
    ("cabeza", "texto"),
    [
        ("PROGRAMA", "PROGRAMA → REGLA PROGRAMA | REGLA"),
        (
            "FACTOR_LOGICO",
            "FACTOR_LOGICO → OP_NOT FACTOR_LOGICO | COMPARACION | PAR_IZQ CONDICION PAR_DER",
        ),
        ("COMPARACION", "COMPARACION → EXPR_ARIT OP_RELACIONAL EXPR_ARIT | EXPR_ARIT EN LISTA"),
        ("LISTA", "LISTA → COR_IZQ VALORES COR_DER"),
        ("ACCION", "ACCION → BLOQUEAR | PERMITIR | REVISAR"),
    ],
)
def test_producciones_del_tf(cabeza: str, texto: str) -> None:
    assert GRAMATICA.produccion(cabeza) == texto


def test_g_en_texto_y_en_json() -> None:
    texto = GRAMATICA.a_texto()
    assert texto.startswith("G = (V, T, P, S)\nV = { PROGRAMA, REGLA, CABECERA")
    assert "S = PROGRAMA" in texto
    datos = GRAMATICA.a_dict()
    assert json.loads(json.dumps(datos)) == datos
    assert datos["P"][0] == {
        "cabeza": "PROGRAMA",
        "alternativas": [["REGLA", "PROGRAMA"], ["REGLA"]],
        "texto": "PROGRAMA → REGLA PROGRAMA | REGLA",
    }


# ---------------------------------------------------------------- DOT (no requiere Graphviz)
def test_dot_del_automata_tiene_afnd_y_afd_lado_a_lado() -> None:
    dot = dot_automata(AUTOMATAS["identificador"])
    assert 'subgraph "cluster_afnd"' in dot
    assert 'subgraph "cluster_afd"' in dot
    assert "ε" in dot  # transiciones vacías del AFND
    assert "doublecircle" in dot
    assert "qe" not in dot  # el estado de error queda implícito: solo en la tabla
    assert 'label="Inicio"' in dot
    assert "#A9D18E" in dot  # estado inicial en verde
    assert 'rankdir="LR"' in dot


def test_dot_con_una_sola_parte() -> None:
    solo_afd = dot_automata(AUTOMATAS["identificador"], "afd")
    assert "cluster_afnd" not in solo_afd
    assert "cluster_afd" in solo_afd
    assert "cluster_afd" not in dot_automata(AUTOMATAS["identificador"], "afnd")


def _solo_afd(id_: str) -> DefinicionAutomata:
    d = AUTOMATAS[id_]
    return DefinicionAutomata(d.id, d.nombre, d.er, d.afd)


def test_automata_sin_afnd_dibuja_solo_el_afd() -> None:
    dot = dot_automata(_solo_afd("numero"))
    assert "cluster_afnd" not in dot
    assert "cluster_afd" in dot
    assert "cluster_afd" in dot_automata(_solo_afd("numero"), "afnd")


def test_parte_desconocida() -> None:
    with pytest.raises(ValueError, match="Parte desconocida"):
        dot_automata(AUTOMATAS["numero"], "xyz")


def test_las_aristas_llevan_los_simbolos_como_en_el_curso() -> None:
    dot = dot_automata(AUTOMATAS["identificador"], "afnd")
    # q2 --A-Z, _--> q2 y q2 --0-9--> q2 son una sola arista con todos sus símbolos
    assert dot.count('"afnd_q2" -> "afnd_q2"') == 1
    assert 'label="A, B, C, …, Z, _, 0, 1, 2, …, 9"' in dot


def test_ficha_del_automata_con_q_sigma_y_delta() -> None:
    datos = datos_automata(AUTOMATAS["numero"])
    afd = datos["afd"]
    assert afd["Q"] == ["q0", "q1", "q2", "q3"]
    assert afd["sigma"] == ["0, 1, 2, …, 9", "."]
    assert afd["delta"][0] == "δ(q0, 0, 1, 2, …, 9) = q1"
    assert afd["filas_transiciones"][0] == {
        "desde": "q0",
        "simbolo": "0, 1, 2, …, 9",
        "hacia": "q1",
    }
    assert afd["con_estado_error"] is True
    afnd = datos["afnd"]
    assert "δ(q1, ε) = {q4}" in afnd["delta"]
    assert afnd["con_estado_error"] is False
    assert datos["acepta"].startswith("Acepta uno o más dígitos")
    assert datos["tabla_delta"]["columnas"][0]["simbolos"] == "0, 1, 2, …, 9"
    assert datos["subconjuntos"][1] == {"estado": "q1", "conjunto": ["q1", "q4"]}


def test_minusculas_con_lambda_como_en_la_hoja() -> None:
    datos = datos_automata(AUTOMATAS["solo_minusculas"])
    assert datos["afnd"]["filas_transiciones"] == [
        {"desde": "q0", "simbolo": "a, b, c, …, z", "hacia": "q0"},
        {"desde": "q0", "simbolo": "λ", "hacia": "q1"},
        {"desde": "q1", "simbolo": "a, b, c, …, z", "hacia": "q1"},
        {"desde": "q1", "simbolo": "λ", "hacia": "q2"},
        {"desde": "q2", "simbolo": "a, b, c, …, z", "hacia": "q2"},
    ]
    assert datos["subconjuntos"] is None  # el AFD se copia de la hoja
    assert 'label="λ"' in dot_automata(AUTOMATAS["solo_minusculas"])


def test_cada_automata_dice_que_acepta() -> None:
    for d in AUTOMATAS.values():
        assert d.acepta.startswith("Acepta"), d.id


def test_el_arbol_sintactico_tiene_un_nodo_por_nodo_y_una_arista_por_enlace() -> None:
    arbol = _arbol(REFERENCIA)
    dot = dot_arbol_sintactico(arbol)
    nodos = len(re.findall(r'^\s+"n\d+" \[', dot, re.MULTILINE))
    aristas = dot.count("->")

    def contar(n: NodoArbol) -> int:
        return 1 + sum(contar(h) for h in n.hijos)

    assert nodos == contar(arbol)
    assert aristas == nodos - 1
    assert "#D9E2F3" in dot and "#E2EFDA" in dot and "#FCE4D6" in dot


def test_el_texto_del_usuario_se_escapa_en_dot() -> None:
    codigo = "REGLA 'a\"b\\c': SI MONTO_TX > 1 ENTONCES BLOQUEAR"
    lexico = analizar_lexico(codigo)
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    analizar(programa)
    dot = dot_arbol_semantico(programa)
    assert "nombre = 'a\\\"b\\\\c'" in dot


# ---------------------------------------------------------------- datos para la interfaz
def test_datos_del_automata_para_la_interfaz() -> None:
    datos = datos_automata(AUTOMATAS["identificador"])
    assert json.loads(json.dumps(datos)) == datos
    assert datos["er"] == "[A-Z_][A-Z0-9_]*"
    assert datos["afnd"]["estados"] == ["q0", "q1", "q2", "q3"]
    assert datos["afd"]["estados"] == ["q0", "q1", "q2", "qe"]
    assert datos["afd"]["aceptacion"] == ["q1", "q2"]
    assert [c["nombre"] for c in datos["tabla_delta"]["columnas"]] == ["letra", "digito", "otro"]
    filas = {f["estado"]: f for f in datos["tabla_delta"]["filas"]}
    assert filas["q0"]["destinos"] == ["q1", "qe", "qe"]
    assert filas["q1"]["destinos"] == ["q2", "q2", None]
    assert (filas["q0"]["tipo"], filas["q1"]["tipo"], filas["qe"]["tipo"]) == (
        "Inicial", "Aceptación", "Error",
    )  # fmt: skip


def test_automata_sin_afnd_lo_informa_como_nulo() -> None:
    datos = datos_automata(_solo_afd("numero"))
    assert datos["afnd"] is None
    assert datos["tabla_afnd"] is None


def test_tabla_del_afnd_con_conjuntos_y_columna_epsilon() -> None:
    tabla = datos_automata(AUTOMATAS["numero"])["tabla_afnd"]
    assert [c["nombre"] for c in tabla["columnas"]] == ["digito", "punto", "otro", "ε"]
    q1 = next(f for f in tabla["filas"] if f["estado"] == "q1")
    assert q1["destinos"] == ["{q1}", "{q2}", None, "{q4}"]


# ---------------------------------------------------------------- SVG (requiere Graphviz)
def _svg_legible(svg: str) -> str:
    return html.unescape(svg)


@pytest.mark.parametrize("id_", list(AUTOMATAS))
def test_los_ocho_automatas_generan_svg(id_: str, graphviz_disponible: None) -> None:
    svg = svg_automata(AUTOMATAS[id_])
    assert "<svg" in svg
    assert svg.count("<g id=") > 5
    assert "AFD" in svg


def test_svg_del_automata_muestra_ambos_recuadros(graphviz_disponible: None) -> None:
    svg = _svg_legible(svg_automata(AUTOMATAS["identificador"]))
    assert "AFND" in svg and "AFD" in svg
    assert "[A-Z_][A-Z0-9_]*" in svg
    assert "ε" in svg


def test_svg_del_arbol_sintactico(graphviz_disponible: None) -> None:
    svg = _svg_legible(svg_arbol_sintactico(_arbol(DERIVACION)))
    assert "<svg" in svg
    for texto in ("PROGRAMA", "CONDICION", "(IDENTIFICADOR)", "MONTO_TX", "REVISAR"):
        assert texto in svg
    assert {"#d9e2f3", "#fce4d6", "#e2efda"} <= set(
        re.findall(r'fill="(#[0-9a-f]{6})"', svg.lower())
    )


def test_svg_del_arbol_semantico_con_atributos(graphviz_disponible: None) -> None:
    lexico = analizar_lexico(REFERENCIA)
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    assert analizar(programa).diagnosticos == []
    svg = _svg_legible(svg_arbol_semantico(programa))
    assert "nombre = 'Monto atipico extranjero'" in svg
    assert "prioridad = 1" in svg
    assert "tipo ↑ = BOOLEANO" in svg
    assert "tipo ↑ = NUMERICO" in svg
    assert "tipoEsperado ↓ = CADENA" in svg
    assert "(heredado)" in svg
    assert "(tabla de símbolos)" in svg
    assert "BLOQUEAR" in svg


def test_svg_del_arbol_semantico_de_varias_reglas(graphviz_disponible: None) -> None:
    lexico = analizar_lexico("SI A > 1 ENTONCES BLOQUEAR\nSI HORA_TX < 3 ENTONCES REVISAR")
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    analizar(programa)
    svg = _svg_legible(svg_arbol_semantico(programa))
    assert "PROGRAMA" in svg
    assert "tipo ↑ = ?" in svg  # A no existe en el catálogo: el tipo queda sin determinar


def test_svg_con_nombre_de_regla_peligroso(graphviz_disponible: None) -> None:
    codigo = "REGLA 'a\"b\\c<x>&': SI MONTO_TX > 1 ENTONCES BLOQUEAR"
    lexico = analizar_lexico(codigo)
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    analizar(programa)
    assert "a&quot;b" in svg_arbol_semantico(programa) or 'a"b' in _svg_legible(
        svg_arbol_semantico(programa)
    )


# ---------------------------------------------------------------- localizar Graphviz
def test_si_no_hay_graphviz_el_mensaje_dice_como_instalarlo(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    monkeypatch.setattr(render, "_carpetas_candidatas", lambda: [])
    with pytest.raises(GraphvizNoDisponibleError, match=r"winget install Graphviz\.Graphviz"):
        render.asegurar_graphviz()


def test_si_dot_no_esta_en_el_path_se_busca_en_la_carpeta_de_instalacion(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "dot.exe").write_text("")
    (tmp_path / "dot").write_text("")
    encontrado: list[str] = []

    def falso_which(nombre: str) -> str | None:
        return str(tmp_path / nombre) if str(tmp_path) in render.os.environ["PATH"] else None

    monkeypatch.setattr(shutil, "which", falso_which)
    monkeypatch.setattr(render, "_carpetas_candidatas", lambda: [tmp_path])
    monkeypatch.setenv("PATH", "/nada")
    encontrado.append(render.asegurar_graphviz())
    assert encontrado[0].startswith(str(tmp_path))
