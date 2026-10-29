# Generated from grammar/AntifraudeParser.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,27,124,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,1,0,4,0,
        28,8,0,11,0,12,0,29,1,0,1,0,1,1,3,1,35,8,1,1,1,1,1,1,1,1,1,1,1,1,
        2,1,2,1,2,1,2,3,2,46,8,2,1,2,1,2,1,3,1,3,1,3,5,3,53,8,3,10,3,12,
        3,56,9,3,1,4,1,4,1,4,5,4,61,8,4,10,4,12,4,64,9,4,1,5,1,5,1,5,1,5,
        1,5,1,5,1,5,3,5,73,8,5,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,3,6,83,8,
        6,1,7,1,7,1,7,1,7,5,7,89,8,7,10,7,12,7,92,9,7,1,7,1,7,1,8,1,8,1,
        8,5,8,99,8,8,10,8,12,8,102,9,8,1,9,1,9,1,9,5,9,107,8,9,10,9,12,9,
        110,9,9,1,10,1,10,1,10,1,10,1,10,1,10,3,10,118,8,10,1,11,1,11,1,
        12,1,12,1,12,0,0,13,0,2,4,6,8,10,12,14,16,18,20,22,24,0,2,2,0,12,
        12,23,24,1,0,5,7,123,0,27,1,0,0,0,2,34,1,0,0,0,4,41,1,0,0,0,6,49,
        1,0,0,0,8,57,1,0,0,0,10,72,1,0,0,0,12,82,1,0,0,0,14,84,1,0,0,0,16,
        95,1,0,0,0,18,103,1,0,0,0,20,117,1,0,0,0,22,119,1,0,0,0,24,121,1,
        0,0,0,26,28,3,2,1,0,27,26,1,0,0,0,28,29,1,0,0,0,29,27,1,0,0,0,29,
        30,1,0,0,0,30,31,1,0,0,0,31,32,5,0,0,1,32,1,1,0,0,0,33,35,3,4,2,
        0,34,33,1,0,0,0,34,35,1,0,0,0,35,36,1,0,0,0,36,37,5,3,0,0,37,38,
        3,6,3,0,38,39,5,4,0,0,39,40,3,24,12,0,40,3,1,0,0,0,41,42,5,1,0,0,
        42,45,5,24,0,0,43,44,5,2,0,0,44,46,5,23,0,0,45,43,1,0,0,0,45,46,
        1,0,0,0,46,47,1,0,0,0,47,48,5,21,0,0,48,5,1,0,0,0,49,54,3,8,4,0,
        50,51,5,9,0,0,51,53,3,8,4,0,52,50,1,0,0,0,53,56,1,0,0,0,54,52,1,
        0,0,0,54,55,1,0,0,0,55,7,1,0,0,0,56,54,1,0,0,0,57,62,3,10,5,0,58,
        59,5,8,0,0,59,61,3,10,5,0,60,58,1,0,0,0,61,64,1,0,0,0,62,60,1,0,
        0,0,62,63,1,0,0,0,63,9,1,0,0,0,64,62,1,0,0,0,65,66,5,10,0,0,66,73,
        3,10,5,0,67,73,3,12,6,0,68,69,5,16,0,0,69,70,3,6,3,0,70,71,5,17,
        0,0,71,73,1,0,0,0,72,65,1,0,0,0,72,67,1,0,0,0,72,68,1,0,0,0,73,11,
        1,0,0,0,74,75,3,16,8,0,75,76,5,13,0,0,76,77,3,16,8,0,77,83,1,0,0,
        0,78,79,3,16,8,0,79,80,5,11,0,0,80,81,3,14,7,0,81,83,1,0,0,0,82,
        74,1,0,0,0,82,78,1,0,0,0,83,13,1,0,0,0,84,85,5,18,0,0,85,90,3,22,
        11,0,86,87,5,20,0,0,87,89,3,22,11,0,88,86,1,0,0,0,89,92,1,0,0,0,
        90,88,1,0,0,0,90,91,1,0,0,0,91,93,1,0,0,0,92,90,1,0,0,0,93,94,5,
        19,0,0,94,15,1,0,0,0,95,100,3,18,9,0,96,97,5,14,0,0,97,99,3,18,9,
        0,98,96,1,0,0,0,99,102,1,0,0,0,100,98,1,0,0,0,100,101,1,0,0,0,101,
        17,1,0,0,0,102,100,1,0,0,0,103,108,3,20,10,0,104,105,5,15,0,0,105,
        107,3,20,10,0,106,104,1,0,0,0,107,110,1,0,0,0,108,106,1,0,0,0,108,
        109,1,0,0,0,109,19,1,0,0,0,110,108,1,0,0,0,111,118,5,22,0,0,112,
        118,3,22,11,0,113,114,5,16,0,0,114,115,3,16,8,0,115,116,5,17,0,0,
        116,118,1,0,0,0,117,111,1,0,0,0,117,112,1,0,0,0,117,113,1,0,0,0,
        118,21,1,0,0,0,119,120,7,0,0,0,120,23,1,0,0,0,121,122,7,1,0,0,122,
        25,1,0,0,0,11,29,34,45,54,62,72,82,90,100,108,117
    ]

class AntifraudeParser ( Parser ):

    grammarFileName = "AntifraudeParser.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'REGLA'", "'PRIORIDAD'", "'SI'", "'ENTONCES'", 
                     "'BLOQUEAR'", "'PERMITIR'", "'REVISAR'", "'Y'", "'O'", 
                     "'NO'", "'EN'", "<INVALID>", "<INVALID>", "<INVALID>", 
                     "<INVALID>", "'('", "')'", "'['", "']'", "','", "':'" ]

    symbolicNames = [ "<INVALID>", "PR_REGLA", "PRIORIDAD", "SI", "ENTONCES", 
                      "BLOQUEAR", "PERMITIR", "REVISAR", "OP_AND", "OP_OR", 
                      "OP_NOT", "EN", "BOOLEANO", "OP_RELACIONAL", "OP_SUMA", 
                      "OP_MULT", "PAR_IZQ", "PAR_DER", "COR_IZQ", "COR_DER", 
                      "COMA", "DOS_PUNTOS", "IDENTIFICADOR", "NUMERO", "CADENA", 
                      "COMENTARIO", "ESPACIO", "ERROR_LEXICO" ]

    RULE_programa = 0
    RULE_regla = 1
    RULE_cabecera = 2
    RULE_condicion = 3
    RULE_terminoLogico = 4
    RULE_factorLogico = 5
    RULE_comparacion = 6
    RULE_lista = 7
    RULE_exprArit = 8
    RULE_termino = 9
    RULE_factor = 10
    RULE_valor = 11
    RULE_accion = 12

    ruleNames =  [ "programa", "regla", "cabecera", "condicion", "terminoLogico", 
                   "factorLogico", "comparacion", "lista", "exprArit", "termino", 
                   "factor", "valor", "accion" ]

    EOF = Token.EOF
    PR_REGLA=1
    PRIORIDAD=2
    SI=3
    ENTONCES=4
    BLOQUEAR=5
    PERMITIR=6
    REVISAR=7
    OP_AND=8
    OP_OR=9
    OP_NOT=10
    EN=11
    BOOLEANO=12
    OP_RELACIONAL=13
    OP_SUMA=14
    OP_MULT=15
    PAR_IZQ=16
    PAR_DER=17
    COR_IZQ=18
    COR_DER=19
    COMA=20
    DOS_PUNTOS=21
    IDENTIFICADOR=22
    NUMERO=23
    CADENA=24
    COMENTARIO=25
    ESPACIO=26
    ERROR_LEXICO=27

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ProgramaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def EOF(self):
            return self.getToken(AntifraudeParser.EOF, 0)

        def regla(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.ReglaContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.ReglaContext,i)


        def getRuleIndex(self):
            return AntifraudeParser.RULE_programa

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPrograma" ):
                return visitor.visitPrograma(self)
            else:
                return visitor.visitChildren(self)




    def programa(self):

        localctx = AntifraudeParser.ProgramaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_programa)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 27 
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while True:
                self.state = 26
                self.regla()
                self.state = 29 
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if not (_la==1 or _la==3):
                    break

            self.state = 31
            self.match(AntifraudeParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ReglaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def SI(self):
            return self.getToken(AntifraudeParser.SI, 0)

        def condicion(self):
            return self.getTypedRuleContext(AntifraudeParser.CondicionContext,0)


        def ENTONCES(self):
            return self.getToken(AntifraudeParser.ENTONCES, 0)

        def accion(self):
            return self.getTypedRuleContext(AntifraudeParser.AccionContext,0)


        def cabecera(self):
            return self.getTypedRuleContext(AntifraudeParser.CabeceraContext,0)


        def getRuleIndex(self):
            return AntifraudeParser.RULE_regla

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitRegla" ):
                return visitor.visitRegla(self)
            else:
                return visitor.visitChildren(self)




    def regla(self):

        localctx = AntifraudeParser.ReglaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_regla)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 34
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==1:
                self.state = 33
                self.cabecera()


            self.state = 36
            self.match(AntifraudeParser.SI)
            self.state = 37
            self.condicion()
            self.state = 38
            self.match(AntifraudeParser.ENTONCES)
            self.state = 39
            self.accion()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class CabeceraContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def PR_REGLA(self):
            return self.getToken(AntifraudeParser.PR_REGLA, 0)

        def CADENA(self):
            return self.getToken(AntifraudeParser.CADENA, 0)

        def DOS_PUNTOS(self):
            return self.getToken(AntifraudeParser.DOS_PUNTOS, 0)

        def PRIORIDAD(self):
            return self.getToken(AntifraudeParser.PRIORIDAD, 0)

        def NUMERO(self):
            return self.getToken(AntifraudeParser.NUMERO, 0)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_cabecera

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitCabecera" ):
                return visitor.visitCabecera(self)
            else:
                return visitor.visitChildren(self)




    def cabecera(self):

        localctx = AntifraudeParser.CabeceraContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_cabecera)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 41
            self.match(AntifraudeParser.PR_REGLA)
            self.state = 42
            self.match(AntifraudeParser.CADENA)
            self.state = 45
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==2:
                self.state = 43
                self.match(AntifraudeParser.PRIORIDAD)
                self.state = 44
                self.match(AntifraudeParser.NUMERO)


            self.state = 47
            self.match(AntifraudeParser.DOS_PUNTOS)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class CondicionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def terminoLogico(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.TerminoLogicoContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.TerminoLogicoContext,i)


        def OP_OR(self, i:int=None):
            if i is None:
                return self.getTokens(AntifraudeParser.OP_OR)
            else:
                return self.getToken(AntifraudeParser.OP_OR, i)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_condicion

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitCondicion" ):
                return visitor.visitCondicion(self)
            else:
                return visitor.visitChildren(self)




    def condicion(self):

        localctx = AntifraudeParser.CondicionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_condicion)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 49
            self.terminoLogico()
            self.state = 54
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==9:
                self.state = 50
                self.match(AntifraudeParser.OP_OR)
                self.state = 51
                self.terminoLogico()
                self.state = 56
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TerminoLogicoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def factorLogico(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.FactorLogicoContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.FactorLogicoContext,i)


        def OP_AND(self, i:int=None):
            if i is None:
                return self.getTokens(AntifraudeParser.OP_AND)
            else:
                return self.getToken(AntifraudeParser.OP_AND, i)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_terminoLogico

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTerminoLogico" ):
                return visitor.visitTerminoLogico(self)
            else:
                return visitor.visitChildren(self)




    def terminoLogico(self):

        localctx = AntifraudeParser.TerminoLogicoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_terminoLogico)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 57
            self.factorLogico()
            self.state = 62
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==8:
                self.state = 58
                self.match(AntifraudeParser.OP_AND)
                self.state = 59
                self.factorLogico()
                self.state = 64
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class FactorLogicoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return AntifraudeParser.RULE_factorLogico

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class AgrupacionContext(FactorLogicoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorLogicoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def PAR_IZQ(self):
            return self.getToken(AntifraudeParser.PAR_IZQ, 0)
        def condicion(self):
            return self.getTypedRuleContext(AntifraudeParser.CondicionContext,0)

        def PAR_DER(self):
            return self.getToken(AntifraudeParser.PAR_DER, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAgrupacion" ):
                return visitor.visitAgrupacion(self)
            else:
                return visitor.visitChildren(self)


    class NegacionContext(FactorLogicoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorLogicoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def OP_NOT(self):
            return self.getToken(AntifraudeParser.OP_NOT, 0)
        def factorLogico(self):
            return self.getTypedRuleContext(AntifraudeParser.FactorLogicoContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNegacion" ):
                return visitor.visitNegacion(self)
            else:
                return visitor.visitChildren(self)


    class FactorComparacionContext(FactorLogicoContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorLogicoContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def comparacion(self):
            return self.getTypedRuleContext(AntifraudeParser.ComparacionContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitFactorComparacion" ):
                return visitor.visitFactorComparacion(self)
            else:
                return visitor.visitChildren(self)



    def factorLogico(self):

        localctx = AntifraudeParser.FactorLogicoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_factorLogico)
        try:
            self.state = 72
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,5,self._ctx)
            if la_ == 1:
                localctx = AntifraudeParser.NegacionContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 65
                self.match(AntifraudeParser.OP_NOT)
                self.state = 66
                self.factorLogico()
                pass

            elif la_ == 2:
                localctx = AntifraudeParser.FactorComparacionContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 67
                self.comparacion()
                pass

            elif la_ == 3:
                localctx = AntifraudeParser.AgrupacionContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 68
                self.match(AntifraudeParser.PAR_IZQ)
                self.state = 69
                self.condicion()
                self.state = 70
                self.match(AntifraudeParser.PAR_DER)
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ComparacionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return AntifraudeParser.RULE_comparacion

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class PertenenciaContext(ComparacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.ComparacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def exprArit(self):
            return self.getTypedRuleContext(AntifraudeParser.ExprAritContext,0)

        def EN(self):
            return self.getToken(AntifraudeParser.EN, 0)
        def lista(self):
            return self.getTypedRuleContext(AntifraudeParser.ListaContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitPertenencia" ):
                return visitor.visitPertenencia(self)
            else:
                return visitor.visitChildren(self)


    class ComparacionRelacionalContext(ComparacionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.ComparacionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def exprArit(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.ExprAritContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.ExprAritContext,i)

        def OP_RELACIONAL(self):
            return self.getToken(AntifraudeParser.OP_RELACIONAL, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitComparacionRelacional" ):
                return visitor.visitComparacionRelacional(self)
            else:
                return visitor.visitChildren(self)



    def comparacion(self):

        localctx = AntifraudeParser.ComparacionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_comparacion)
        try:
            self.state = 82
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,6,self._ctx)
            if la_ == 1:
                localctx = AntifraudeParser.ComparacionRelacionalContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 74
                self.exprArit()
                self.state = 75
                self.match(AntifraudeParser.OP_RELACIONAL)
                self.state = 76
                self.exprArit()
                pass

            elif la_ == 2:
                localctx = AntifraudeParser.PertenenciaContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 78
                self.exprArit()
                self.state = 79
                self.match(AntifraudeParser.EN)
                self.state = 80
                self.lista()
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ListaContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def COR_IZQ(self):
            return self.getToken(AntifraudeParser.COR_IZQ, 0)

        def valor(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.ValorContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.ValorContext,i)


        def COR_DER(self):
            return self.getToken(AntifraudeParser.COR_DER, 0)

        def COMA(self, i:int=None):
            if i is None:
                return self.getTokens(AntifraudeParser.COMA)
            else:
                return self.getToken(AntifraudeParser.COMA, i)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_lista

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitLista" ):
                return visitor.visitLista(self)
            else:
                return visitor.visitChildren(self)




    def lista(self):

        localctx = AntifraudeParser.ListaContext(self, self._ctx, self.state)
        self.enterRule(localctx, 14, self.RULE_lista)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 84
            self.match(AntifraudeParser.COR_IZQ)
            self.state = 85
            self.valor()
            self.state = 90
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==20:
                self.state = 86
                self.match(AntifraudeParser.COMA)
                self.state = 87
                self.valor()
                self.state = 92
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 93
            self.match(AntifraudeParser.COR_DER)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExprAritContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def termino(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.TerminoContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.TerminoContext,i)


        def OP_SUMA(self, i:int=None):
            if i is None:
                return self.getTokens(AntifraudeParser.OP_SUMA)
            else:
                return self.getToken(AntifraudeParser.OP_SUMA, i)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_exprArit

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitExprArit" ):
                return visitor.visitExprArit(self)
            else:
                return visitor.visitChildren(self)




    def exprArit(self):

        localctx = AntifraudeParser.ExprAritContext(self, self._ctx, self.state)
        self.enterRule(localctx, 16, self.RULE_exprArit)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 95
            self.termino()
            self.state = 100
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==14:
                self.state = 96
                self.match(AntifraudeParser.OP_SUMA)
                self.state = 97
                self.termino()
                self.state = 102
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TerminoContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def factor(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(AntifraudeParser.FactorContext)
            else:
                return self.getTypedRuleContext(AntifraudeParser.FactorContext,i)


        def OP_MULT(self, i:int=None):
            if i is None:
                return self.getTokens(AntifraudeParser.OP_MULT)
            else:
                return self.getToken(AntifraudeParser.OP_MULT, i)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_termino

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitTermino" ):
                return visitor.visitTermino(self)
            else:
                return visitor.visitChildren(self)




    def termino(self):

        localctx = AntifraudeParser.TerminoContext(self, self._ctx, self.state)
        self.enterRule(localctx, 18, self.RULE_termino)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 103
            self.factor()
            self.state = 108
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==15:
                self.state = 104
                self.match(AntifraudeParser.OP_MULT)
                self.state = 105
                self.factor()
                self.state = 110
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class FactorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return AntifraudeParser.RULE_factor

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)



    class FactorAgrupadoContext(FactorContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def PAR_IZQ(self):
            return self.getToken(AntifraudeParser.PAR_IZQ, 0)
        def exprArit(self):
            return self.getTypedRuleContext(AntifraudeParser.ExprAritContext,0)

        def PAR_DER(self):
            return self.getToken(AntifraudeParser.PAR_DER, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitFactorAgrupado" ):
                return visitor.visitFactorAgrupado(self)
            else:
                return visitor.visitChildren(self)


    class FactorIdentificadorContext(FactorContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def IDENTIFICADOR(self):
            return self.getToken(AntifraudeParser.IDENTIFICADOR, 0)

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitFactorIdentificador" ):
                return visitor.visitFactorIdentificador(self)
            else:
                return visitor.visitChildren(self)


    class FactorValorContext(FactorContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a AntifraudeParser.FactorContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def valor(self):
            return self.getTypedRuleContext(AntifraudeParser.ValorContext,0)


        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitFactorValor" ):
                return visitor.visitFactorValor(self)
            else:
                return visitor.visitChildren(self)



    def factor(self):

        localctx = AntifraudeParser.FactorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 20, self.RULE_factor)
        try:
            self.state = 117
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [22]:
                localctx = AntifraudeParser.FactorIdentificadorContext(self, localctx)
                self.enterOuterAlt(localctx, 1)
                self.state = 111
                self.match(AntifraudeParser.IDENTIFICADOR)
                pass
            elif token in [12, 23, 24]:
                localctx = AntifraudeParser.FactorValorContext(self, localctx)
                self.enterOuterAlt(localctx, 2)
                self.state = 112
                self.valor()
                pass
            elif token in [16]:
                localctx = AntifraudeParser.FactorAgrupadoContext(self, localctx)
                self.enterOuterAlt(localctx, 3)
                self.state = 113
                self.match(AntifraudeParser.PAR_IZQ)
                self.state = 114
                self.exprArit()
                self.state = 115
                self.match(AntifraudeParser.PAR_DER)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ValorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NUMERO(self):
            return self.getToken(AntifraudeParser.NUMERO, 0)

        def CADENA(self):
            return self.getToken(AntifraudeParser.CADENA, 0)

        def BOOLEANO(self):
            return self.getToken(AntifraudeParser.BOOLEANO, 0)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_valor

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitValor" ):
                return visitor.visitValor(self)
            else:
                return visitor.visitChildren(self)




    def valor(self):

        localctx = AntifraudeParser.ValorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_valor)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 119
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 25169920) != 0)):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class AccionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def BLOQUEAR(self):
            return self.getToken(AntifraudeParser.BLOQUEAR, 0)

        def PERMITIR(self):
            return self.getToken(AntifraudeParser.PERMITIR, 0)

        def REVISAR(self):
            return self.getToken(AntifraudeParser.REVISAR, 0)

        def getRuleIndex(self):
            return AntifraudeParser.RULE_accion

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitAccion" ):
                return visitor.visitAccion(self)
            else:
                return visitor.visitChildren(self)




    def accion(self):

        localctx = AntifraudeParser.AccionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 24, self.RULE_accion)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 121
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 224) != 0)):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





