"""Constructor del AST: Visitor de ANTLR -> nodos del dominio (§4.2).

* Las repeticiones EBNF ``X (op X)*`` se encadenan a la izquierda: ``1 - 2 - 3`` = ``(1 - 2) - 3``.
* Las agrupaciones con paréntesis no generan nodo.
* La posición de un operador binario es la de su operando izquierdo (donde empieza la expresión).
* Los atributos ``tipo`` quedan en None: los llena el analizador semántico.
"""

# ruff: noqa: N802  (los métodos visitX los nombra ANTLR)

from collections.abc import Callable, Sequence
from typing import Any

from centinela.domain.ast import (
    Comparacion,
    Expresion,
    Identificador,
    Lista,
    Literal,
    Negacion,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
)
from centinela.domain.tipos import Accion, Posicion
from centinela.frontend.generated.AntifraudeParser import AntifraudeParser
from centinela.frontend.generated.AntifraudeParserVisitor import AntifraudeParserVisitor


def _pos(token: Any) -> Posicion:
    return Posicion(token.line, token.column)


def _numero(lexema: str) -> int | float:
    return float(lexema) if "." in lexema else int(lexema)


def _sin_comillas(lexema: str) -> str:
    return lexema[1:-1]


class ConstructorAST(AntifraudeParserVisitor):
    def _expr(self, ctx: Any) -> Expresion:
        nodo: Expresion = self.visit(ctx)
        return nodo

    # ------------------------------------------------------------ programa y regla
    def visitPrograma(self, ctx: Any) -> Programa:
        return Programa([self.visit(r) for r in ctx.regla()], pos=_pos(ctx.start))

    def visitRegla(self, ctx: Any) -> Regla:
        nombre: str | None = None
        prioridad: int | None = None
        cabecera = ctx.cabecera()
        if cabecera is not None:
            nombre = _sin_comillas(cabecera.CADENA().getText())
            if cabecera.NUMERO() is not None:
                prioridad = int(_numero(cabecera.NUMERO().getText()))
        return Regla(
            nombre,
            prioridad,
            self.visit(ctx.condicion()),
            Accion[ctx.accion().getText()],
            pos=_pos(ctx.SI().symbol),
        )

    # ------------------------------------------------------------ condiciones
    @staticmethod
    def _encadenar(
        operandos: Sequence[Expresion],
        operadores: Sequence[str],
        crear: Callable[[str, Expresion, Expresion], Expresion],
    ) -> Expresion:
        resultado = operandos[0]
        for op, der in zip(operadores, operandos[1:], strict=True):
            resultado = crear(op, resultado, der)
        return resultado

    def visitCondicion(self, ctx: Any) -> Expresion:
        return self._encadenar(
            [self.visit(t) for t in ctx.terminoLogico()],
            ["O"] * len(ctx.OP_OR()),
            lambda op, izq, der: OpLogico(op, izq, der, pos=izq.pos),
        )

    def visitTerminoLogico(self, ctx: Any) -> Expresion:
        return self._encadenar(
            [self.visit(f) for f in ctx.factorLogico()],
            ["Y"] * len(ctx.OP_AND()),
            lambda op, izq, der: OpLogico(op, izq, der, pos=izq.pos),
        )

    def visitNegacion(self, ctx: Any) -> Negacion:
        return Negacion(self.visit(ctx.factorLogico()), pos=_pos(ctx.OP_NOT().symbol))

    def visitFactorComparacion(self, ctx: Any) -> Expresion:
        return self._expr(ctx.comparacion())

    def visitAgrupacion(self, ctx: Any) -> Expresion:
        return self._expr(ctx.condicion())

    def visitComparacionRelacional(self, ctx: Any) -> Comparacion:
        izq, der = (self.visit(e) for e in ctx.exprArit())
        return Comparacion(ctx.OP_RELACIONAL().getText(), izq, der, pos=izq.pos)

    def visitPertenencia(self, ctx: Any) -> Pertenencia:
        expr = self.visit(ctx.exprArit())
        return Pertenencia(expr, self.visit(ctx.lista()), pos=expr.pos)

    def visitLista(self, ctx: Any) -> Lista:
        return Lista([self.visit(v) for v in ctx.valor()], pos=_pos(ctx.COR_IZQ().symbol))

    # ------------------------------------------------------------ expresiones aritméticas
    def visitExprArit(self, ctx: Any) -> Expresion:
        return self._encadenar(
            [self.visit(t) for t in ctx.termino()],
            [o.getText() for o in ctx.OP_SUMA()],
            lambda op, izq, der: OpAritmetico(op, izq, der, pos=izq.pos),
        )

    def visitTermino(self, ctx: Any) -> Expresion:
        return self._encadenar(
            [self.visit(f) for f in ctx.factor()],
            [o.getText() for o in ctx.OP_MULT()],
            lambda op, izq, der: OpAritmetico(op, izq, der, pos=izq.pos),
        )

    def visitFactorIdentificador(self, ctx: Any) -> Identificador:
        return Identificador(ctx.getText(), pos=_pos(ctx.start))

    def visitFactorValor(self, ctx: Any) -> Literal:
        return self.visitValor(ctx.valor())

    def visitFactorAgrupado(self, ctx: Any) -> Expresion:
        return self._expr(ctx.exprArit())

    def visitValor(self, ctx: Any) -> Literal:
        texto = ctx.getText()
        pos = _pos(ctx.start)
        if ctx.NUMERO() is not None:
            return Literal(_numero(texto), "NUMERO", pos=pos)
        if ctx.CADENA() is not None:
            return Literal(_sin_comillas(texto), "CADENA", pos=pos)
        return Literal(texto == "VERDADERO", "BOOLEANO", pos=pos)


def construir_ast(contexto: AntifraudeParser.ProgramaContext) -> Programa:
    """Convierte el parse tree (sin errores sintácticos) en el AST del dominio."""
    programa: Programa = ConstructorAST().visit(contexto)
    return programa
