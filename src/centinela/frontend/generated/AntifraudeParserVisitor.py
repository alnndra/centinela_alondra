# Generated from grammar/AntifraudeParser.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .AntifraudeParser import AntifraudeParser
else:
    from AntifraudeParser import AntifraudeParser

# This class defines a complete generic visitor for a parse tree produced by AntifraudeParser.

class AntifraudeParserVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by AntifraudeParser#programa.
    def visitPrograma(self, ctx:AntifraudeParser.ProgramaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#regla.
    def visitRegla(self, ctx:AntifraudeParser.ReglaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#cabecera.
    def visitCabecera(self, ctx:AntifraudeParser.CabeceraContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#condicion.
    def visitCondicion(self, ctx:AntifraudeParser.CondicionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#terminoLogico.
    def visitTerminoLogico(self, ctx:AntifraudeParser.TerminoLogicoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#negacion.
    def visitNegacion(self, ctx:AntifraudeParser.NegacionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#factorComparacion.
    def visitFactorComparacion(self, ctx:AntifraudeParser.FactorComparacionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#agrupacion.
    def visitAgrupacion(self, ctx:AntifraudeParser.AgrupacionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#comparacionRelacional.
    def visitComparacionRelacional(self, ctx:AntifraudeParser.ComparacionRelacionalContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#pertenencia.
    def visitPertenencia(self, ctx:AntifraudeParser.PertenenciaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#lista.
    def visitLista(self, ctx:AntifraudeParser.ListaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#exprArit.
    def visitExprArit(self, ctx:AntifraudeParser.ExprAritContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#termino.
    def visitTermino(self, ctx:AntifraudeParser.TerminoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#factorIdentificador.
    def visitFactorIdentificador(self, ctx:AntifraudeParser.FactorIdentificadorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#factorValor.
    def visitFactorValor(self, ctx:AntifraudeParser.FactorValorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#factorAgrupado.
    def visitFactorAgrupado(self, ctx:AntifraudeParser.FactorAgrupadoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#valor.
    def visitValor(self, ctx:AntifraudeParser.ValorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by AntifraudeParser#accion.
    def visitAccion(self, ctx:AntifraudeParser.AccionContext):
        return self.visitChildren(ctx)



del AntifraudeParser