parser grammar AntifraudeParser;
options { tokenVocab = AntifraudeLexer; }

programa       : regla+ EOF ;
regla          : cabecera? SI condicion ENTONCES accion ;
cabecera       : PR_REGLA CADENA (PRIORIDAD NUMERO)? DOS_PUNTOS ;
condicion      : terminoLogico (OP_OR terminoLogico)* ;
terminoLogico  : factorLogico (OP_AND factorLogico)* ;
factorLogico   : OP_NOT factorLogico                    # negacion
               | comparacion                            # factorComparacion
               | PAR_IZQ condicion PAR_DER              # agrupacion
               ;
comparacion    : exprArit OP_RELACIONAL exprArit        # comparacionRelacional
               | exprArit EN lista                      # pertenencia
               ;
lista          : COR_IZQ valor (COMA valor)* COR_DER ;
exprArit       : termino (OP_SUMA termino)* ;
termino        : factor (OP_MULT factor)* ;
factor         : IDENTIFICADOR                          # factorIdentificador
               | valor                                  # factorValor
               | PAR_IZQ exprArit PAR_DER               # factorAgrupado
               ;
valor          : NUMERO | CADENA | BOOLEANO ;
accion         : BLOQUEAR | PERMITIR | REVISAR ;
