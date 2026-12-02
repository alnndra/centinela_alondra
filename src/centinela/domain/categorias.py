"""Tokens del lenguaje como *agrupadores* (categorías léxicas) y sus lexemas.

Un token es una categoría que agrupa lexemas: ``SI`` no es un token, es un lexema del token
PALABRA_RESERVADA; ``>`` y ``>=`` son lexemas del mismo token OP_RELACIONAL. El lexer de ANTLR
conserva internamente un tipo por palabra (el parser necesita distinguir ``SI`` de
``ENTONCES``), pero la fase léxica informa cada lexema con su agrupador.
"""

from dataclasses import dataclass

from centinela.domain.catalogo import CATALOGO


@dataclass(frozen=True)
class CategoriaLexica:
    token: str  # nombre del agrupador
    descripcion: str
    lexemas: tuple[str, ...]  # todos los lexemas (o ejemplos, si el conjunto es infinito)
    regex: str  # notación regex
    lenguaje: str  # conjuntos que forman el lenguaje
    notacion: str  # la ER en notación por conjuntos
    tipos_antlr: tuple[str, ...]  # tipos internos del lexer que pertenecen al agrupador
    automata: str  # id del autómata que reconoce el token
    lexemas_finitos: bool = True  # False: ``lexemas`` son solo ejemplos


CATEGORIAS: tuple[CategoriaLexica, ...] = (
    CategoriaLexica(
        "PALABRA_RESERVADA",
        "Palabras que estructuran la regla",
        ("REGLA", "PRIORIDAD", "SI", "ENTONCES", "EN"),
        "REGLA|PRIORIDAD|SI|ENTONCES|EN",
        "PR = {REGLA, PRIORIDAD, SI, ENTONCES, EN}",
        "PR",
        ("PR_REGLA", "PRIORIDAD", "SI", "ENTONCES", "EN"),
        "palabra_reservada",
    ),
    CategoriaLexica(
        "ACCION",
        "Decisión que toma la regla",
        ("BLOQUEAR", "PERMITIR", "REVISAR"),
        "BLOQUEAR|PERMITIR|REVISAR",
        "AC = {BLOQUEAR, PERMITIR, REVISAR}",
        "AC",
        ("BLOQUEAR", "PERMITIR", "REVISAR"),
        "accion",
    ),
    CategoriaLexica(
        "OP_LOGICO",
        "Conjunción, disyunción y negación",
        ("Y", "O", "NO"),
        "Y|O|NO",
        "LG = {Y, O, NO}",
        "LG",
        ("OP_AND", "OP_OR", "OP_NOT"),
        "op_logico",
    ),
    CategoriaLexica(
        "OP_RELACIONAL",
        "Comparación entre dos expresiones",
        (">", "<", ">=", "<=", "==", "!="),
        ">=|<=|==|!=|>|<",
        "M = {>, <} · I = {=} · A = {!}",
        "M I? ∪ (I ∪ A) I",
        ("OP_RELACIONAL",),
        "op_relacional",
    ),
    CategoriaLexica(
        "OP_ARITMETICO",
        "Suma, resta, multiplicación y división",
        ("+", "-", "*", "/"),
        "[+\\-*/]",
        "AR = {+, -, *, /}",
        "AR",
        ("OP_SUMA", "OP_MULT"),
        "op_aritmetico",
    ),
    CategoriaLexica(
        "DELIMITADOR",
        "Paréntesis, corchetes, coma y dos puntos",
        ("(", ")", "[", "]", ",", ":"),
        "[()\\[\\],:]",
        "S = {(, ), [, ], ,, :}",
        "S",
        ("PAR_IZQ", "PAR_DER", "COR_IZQ", "COR_DER", "COMA", "DOS_PUNTOS"),
        "delimitador",
    ),
    CategoriaLexica(
        "IDENTIFICADOR",
        "Campos de la transacción",
        tuple(c.identificador for c in CATALOGO),
        "[A-Z_][A-Z0-9_]*",
        "L = {A, …, Z, _} · D = {0, …, 9}",
        "L (L ∪ D)*",
        ("IDENTIFICADOR",),
        "identificador",
        lexemas_finitos=False,
    ),
    CategoriaLexica(
        "NUMERO",
        "Números enteros y decimales",
        ("5000", "3", "250.50"),
        "[0-9]+(\\.[0-9]+)?",
        "D = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9} · P = {.}",
        "D⁺ (P D⁺)?",
        ("NUMERO",),
        "numero",
        lexemas_finitos=False,
    ),
    CategoriaLexica(
        "CADENA",
        "Texto entre comillas simples",
        ("'VE'", "'NG'", "'WEB'", "'ALTO_RIESGO'"),
        "'[^'\\r\\n]*'",
        "C = {'} · T = Σ − {', \\r, \\n}",
        "C T* C",
        ("CADENA",),
        "cadena",
        lexemas_finitos=False,
    ),
    CategoriaLexica(
        "BOOLEANO",
        "Valores lógicos",
        ("VERDADERO", "FALSO"),
        "VERDADERO|FALSO",
        "B = {VERDADERO, FALSO}",
        "B",
        ("BOOLEANO",),
        "booleano",
    ),
)

ERROR_LEXICO = "ERROR_LEXICO"

AGRUPADOR_DE_TIPO: dict[str, str] = {
    tipo: categoria.token for categoria in CATEGORIAS for tipo in categoria.tipos_antlr
}


def agrupador(tipo_antlr: str) -> str:
    """Token (agrupador) de un tipo interno del lexer; ERROR_LEXICO se mantiene."""
    return AGRUPADOR_DE_TIPO.get(tipo_antlr, tipo_antlr)
