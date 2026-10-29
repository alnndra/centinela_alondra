lexer grammar AntifraudeLexer;

// ---- Palabras reservadas (van antes de IDENTIFICADOR: prioridad por orden) ----
PR_REGLA   : 'REGLA' ;
PRIORIDAD  : 'PRIORIDAD' ;
SI         : 'SI' ;
ENTONCES   : 'ENTONCES' ;
BLOQUEAR   : 'BLOQUEAR' ;
PERMITIR   : 'PERMITIR' ;
REVISAR    : 'REVISAR' ;
OP_AND     : 'Y' ;
OP_OR      : 'O' ;
OP_NOT     : 'NO' ;
EN         : 'EN' ;
BOOLEANO   : 'VERDADERO' | 'FALSO' ;

// ---- Operadores y delimitadores ----
OP_RELACIONAL : '>=' | '<=' | '==' | '!=' | '>' | '<' ;
OP_SUMA    : '+' | '-' ;
OP_MULT    : '*' | '/' ;
PAR_IZQ    : '(' ;
PAR_DER    : ')' ;
COR_IZQ    : '[' ;
COR_DER    : ']' ;
COMA       : ',' ;
DOS_PUNTOS : ':' ;

// ---- Categorías con expresión regular (Parte 1 - Modelar) ----
IDENTIFICADOR : [A-Z_] [A-Z0-9_]* ;
NUMERO        : [0-9]+ ('.' [0-9]+)? ;
CADENA        : '\'' ~['\r\n]* '\'' ;

// ---- Ignorados ----
COMENTARIO : '#' ~[\r\n]* -> skip ;
ESPACIO    : [ \t\r\n]+ -> skip ;

// ---- Cualquier otro símbolo: error léxico controlado ----
ERROR_LEXICO : . ;
