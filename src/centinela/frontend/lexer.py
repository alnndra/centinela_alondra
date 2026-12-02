"""Análisis léxico: tabla de tokens (lexema + token agrupador) y diagnósticos LEX001/LEX002."""

from dataclasses import dataclass

from antlr4 import CommonTokenStream, InputStream, Token

from centinela.domain.categorias import agrupador
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.domain.resultado import TokenInfo
from centinela.frontend.generated.AntifraudeLexer import AntifraudeLexer


@dataclass
class ResultadoLexico:
    tokens: list[TokenInfo]
    diagnosticos: list[Diagnostico]
    flujo: CommonTokenStream  # ya llenado; lo consume el parser


def _diagnostico(token: Token) -> Diagnostico:
    if token.text == "'":
        return crear("LEX002", token.line, token.column)
    return crear("LEX001", token.line, token.column, simbolo=token.text)


def analizar_lexico(codigo: str) -> ResultadoLexico:
    """Tokeniza todo el texto; ``ERROR_LEXICO`` con ``'`` es LEX002 y cualquier otro, LEX001."""
    lexer = AntifraudeLexer(InputStream(codigo))
    lexer.removeErrorListeners()
    flujo = CommonTokenStream(lexer)
    flujo.fill()
    tokens: list[TokenInfo] = []
    diagnosticos: list[Diagnostico] = []
    for token in flujo.tokens:
        if token.type == Token.EOF:
            continue
        nombre = agrupador(AntifraudeLexer.symbolicNames[token.type])  # SI -> PALABRA_RESERVADA
        tokens.append(TokenInfo(len(tokens) + 1, token.text, nombre, token.line, token.column))
        if token.type == AntifraudeLexer.ERROR_LEXICO:
            diagnosticos.append(_diagnostico(token))
    return ResultadoLexico(tokens, diagnosticos, flujo)
