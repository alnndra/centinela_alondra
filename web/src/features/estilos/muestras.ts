/* Datos de muestra para /estilos, generados con el compilador real (regla de referencia,
 * casos L01, S02 y E02 del corpus y la gramática G). No editar a mano. */
import type { Diagnostico, Gramatica, ResultadoCompilacion } from "@/api/modelos";

export const MUESTRAS: {
  referencia: ResultadoCompilacion;
  casos: Record<"L01" | "S02" | "E02", string>;
  diagnosticosCasos: Record<"L01" | "S02" | "E02", Diagnostico[]>;
  advertencia: Diagnostico[];
  gramatica: Gramatica;
} = {
  referencia: {
    codigo_fuente:
      "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\nSI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n",
    exitosa: true,
    tokens: [
      {
        indice: 1,
        lexema: "REGLA",
        token: "PALABRA_RESERVADA",
        linea: 1,
        columna: 0,
      },
      {
        indice: 2,
        lexema: "'Monto atipico extranjero'",
        token: "CADENA",
        linea: 1,
        columna: 6,
      },
      {
        indice: 3,
        lexema: "PRIORIDAD",
        token: "PALABRA_RESERVADA",
        linea: 1,
        columna: 33,
      },
      {
        indice: 4,
        lexema: "1",
        token: "NUMERO",
        linea: 1,
        columna: 43,
      },
      {
        indice: 5,
        lexema: ":",
        token: "DELIMITADOR",
        linea: 1,
        columna: 44,
      },
      {
        indice: 6,
        lexema: "SI",
        token: "PALABRA_RESERVADA",
        linea: 2,
        columna: 0,
      },
      {
        indice: 7,
        lexema: "MONTO_TX",
        token: "IDENTIFICADOR",
        linea: 2,
        columna: 3,
      },
      {
        indice: 8,
        lexema: ">",
        token: "OP_RELACIONAL",
        linea: 2,
        columna: 12,
      },
      {
        indice: 9,
        lexema: "PROMEDIO_30D",
        token: "IDENTIFICADOR",
        linea: 2,
        columna: 14,
      },
      {
        indice: 10,
        lexema: "*",
        token: "OP_ARITMETICO",
        linea: 2,
        columna: 27,
      },
      {
        indice: 11,
        lexema: "3",
        token: "NUMERO",
        linea: 2,
        columna: 29,
      },
      {
        indice: 12,
        lexema: "Y",
        token: "OP_LOGICO",
        linea: 2,
        columna: 31,
      },
      {
        indice: 13,
        lexema: "PAIS_ORIGEN",
        token: "IDENTIFICADOR",
        linea: 2,
        columna: 33,
      },
      {
        indice: 14,
        lexema: "EN",
        token: "PALABRA_RESERVADA",
        linea: 2,
        columna: 45,
      },
      {
        indice: 15,
        lexema: "[",
        token: "DELIMITADOR",
        linea: 2,
        columna: 48,
      },
      {
        indice: 16,
        lexema: "'VE'",
        token: "CADENA",
        linea: 2,
        columna: 49,
      },
      {
        indice: 17,
        lexema: ",",
        token: "DELIMITADOR",
        linea: 2,
        columna: 53,
      },
      {
        indice: 18,
        lexema: "'NG'",
        token: "CADENA",
        linea: 2,
        columna: 55,
      },
      {
        indice: 19,
        lexema: "]",
        token: "DELIMITADOR",
        linea: 2,
        columna: 59,
      },
      {
        indice: 20,
        lexema: "ENTONCES",
        token: "PALABRA_RESERVADA",
        linea: 2,
        columna: 61,
      },
      {
        indice: 21,
        lexema: "BLOQUEAR",
        token: "ACCION",
        linea: 2,
        columna: 70,
      },
    ],
    arbol_sintactico: {
      nombre: "PROGRAMA",
      lexema: null,
      hijos: [
        {
          nombre: "REGLA",
          lexema: null,
          hijos: [
            {
              nombre: "CABECERA",
              lexema: null,
              hijos: [
                {
                  nombre: "PR_REGLA",
                  lexema: "REGLA",
                  hijos: [],
                },
                {
                  nombre: "CADENA",
                  lexema: "'Monto atipico extranjero'",
                  hijos: [],
                },
                {
                  nombre: "PRIORIDAD",
                  lexema: "PRIORIDAD",
                  hijos: [],
                },
                {
                  nombre: "NUMERO",
                  lexema: "1",
                  hijos: [],
                },
                {
                  nombre: "DOS_PUNTOS",
                  lexema: ":",
                  hijos: [],
                },
              ],
            },
            {
              nombre: "SI",
              lexema: "SI",
              hijos: [],
            },
            {
              nombre: "CONDICION",
              lexema: null,
              hijos: [
                {
                  nombre: "TERMINO_LOGICO",
                  lexema: null,
                  hijos: [
                    {
                      nombre: "FACTOR_LOGICO",
                      lexema: null,
                      hijos: [
                        {
                          nombre: "COMPARACION",
                          lexema: null,
                          hijos: [
                            {
                              nombre: "EXPR_ARIT",
                              lexema: null,
                              hijos: [
                                {
                                  nombre: "TERMINO",
                                  lexema: null,
                                  hijos: [
                                    {
                                      nombre: "FACTOR",
                                      lexema: null,
                                      hijos: [
                                        {
                                          nombre: "IDENTIFICADOR",
                                          lexema: "MONTO_TX",
                                          hijos: [],
                                        },
                                      ],
                                    },
                                  ],
                                },
                              ],
                            },
                            {
                              nombre: "OP_RELACIONAL",
                              lexema: ">",
                              hijos: [],
                            },
                            {
                              nombre: "EXPR_ARIT",
                              lexema: null,
                              hijos: [
                                {
                                  nombre: "TERMINO",
                                  lexema: null,
                                  hijos: [
                                    {
                                      nombre: "FACTOR",
                                      lexema: null,
                                      hijos: [
                                        {
                                          nombre: "IDENTIFICADOR",
                                          lexema: "PROMEDIO_30D",
                                          hijos: [],
                                        },
                                      ],
                                    },
                                    {
                                      nombre: "OP_MULT",
                                      lexema: "*",
                                      hijos: [],
                                    },
                                    {
                                      nombre: "FACTOR",
                                      lexema: null,
                                      hijos: [
                                        {
                                          nombre: "VALOR",
                                          lexema: null,
                                          hijos: [
                                            {
                                              nombre: "NUMERO",
                                              lexema: "3",
                                              hijos: [],
                                            },
                                          ],
                                        },
                                      ],
                                    },
                                  ],
                                },
                              ],
                            },
                          ],
                        },
                      ],
                    },
                    {
                      nombre: "OP_AND",
                      lexema: "Y",
                      hijos: [],
                    },
                    {
                      nombre: "FACTOR_LOGICO",
                      lexema: null,
                      hijos: [
                        {
                          nombre: "COMPARACION",
                          lexema: null,
                          hijos: [
                            {
                              nombre: "EXPR_ARIT",
                              lexema: null,
                              hijos: [
                                {
                                  nombre: "TERMINO",
                                  lexema: null,
                                  hijos: [
                                    {
                                      nombre: "FACTOR",
                                      lexema: null,
                                      hijos: [
                                        {
                                          nombre: "IDENTIFICADOR",
                                          lexema: "PAIS_ORIGEN",
                                          hijos: [],
                                        },
                                      ],
                                    },
                                  ],
                                },
                              ],
                            },
                            {
                              nombre: "EN",
                              lexema: "EN",
                              hijos: [],
                            },
                            {
                              nombre: "LISTA",
                              lexema: null,
                              hijos: [
                                {
                                  nombre: "COR_IZQ",
                                  lexema: "[",
                                  hijos: [],
                                },
                                {
                                  nombre: "VALOR",
                                  lexema: null,
                                  hijos: [
                                    {
                                      nombre: "CADENA",
                                      lexema: "'VE'",
                                      hijos: [],
                                    },
                                  ],
                                },
                                {
                                  nombre: "COMA",
                                  lexema: ",",
                                  hijos: [],
                                },
                                {
                                  nombre: "VALOR",
                                  lexema: null,
                                  hijos: [
                                    {
                                      nombre: "CADENA",
                                      lexema: "'NG'",
                                      hijos: [],
                                    },
                                  ],
                                },
                                {
                                  nombre: "COR_DER",
                                  lexema: "]",
                                  hijos: [],
                                },
                              ],
                            },
                          ],
                        },
                      ],
                    },
                  ],
                },
              ],
            },
            {
              nombre: "ENTONCES",
              lexema: "ENTONCES",
              hijos: [],
            },
            {
              nombre: "ACCION",
              lexema: null,
              hijos: [
                {
                  nombre: "BLOQUEAR",
                  lexema: "BLOQUEAR",
                  hijos: [],
                },
              ],
            },
          ],
        },
      ],
    },
    derivacion: [
      "PROGRAMA ⇒ REGLA",
      "⇒ CABECERA SI CONDICION ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI CONDICION ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI TERMINO_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI TERMINO_LOGICO OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI FACTOR_LOGICO OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI COMPARACION OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI EXPR_ARIT OP_RELACIONAL EXPR_ARIT OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI TERMINO OP_RELACIONAL EXPR_ARIT OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI FACTOR OP_RELACIONAL EXPR_ARIT OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL EXPR_ARIT OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL TERMINO OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL TERMINO OP_MULT FACTOR OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL FACTOR OP_MULT FACTOR OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT FACTOR OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT VALOR OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND FACTOR_LOGICO ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND COMPARACION ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND EXPR_ARIT EN LISTA ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND TERMINO EN LISTA ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND FACTOR EN LISTA ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN LISTA ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ VALORES COR_DER ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ VALORES COMA VALOR COR_DER ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ VALOR COMA VALOR COR_DER ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ CADENA COMA VALOR COR_DER ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ CADENA COMA CADENA COR_DER ENTONCES ACCION",
      "⇒ PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO OP_AND IDENTIFICADOR EN COR_IZQ CADENA COMA CADENA COR_DER ENTONCES BLOQUEAR",
    ],
    ast: {
      nodo: "Programa",
      reglas: [
        {
          nodo: "Regla",
          nombre: "Monto atipico extranjero",
          prioridad: 1,
          accion: "BLOQUEAR",
          condicion: {
            nodo: "OpLogico",
            op: "Y",
            izq: {
              nodo: "Comparacion",
              op: ">",
              izq: {
                nodo: "Identificador",
                nombre: "MONTO_TX",
                tipo: "NUMERICO",
                pos: {
                  linea: 2,
                  columna: 3,
                },
              },
              der: {
                nodo: "OpAritmetico",
                op: "*",
                izq: {
                  nodo: "Identificador",
                  nombre: "PROMEDIO_30D",
                  tipo: "NUMERICO",
                  pos: {
                    linea: 2,
                    columna: 14,
                  },
                },
                der: {
                  nodo: "Literal",
                  valor: 3,
                  tipo_lexico: "NUMERO",
                  tipo: "NUMERICO",
                  pos: {
                    linea: 2,
                    columna: 29,
                  },
                },
                tipo: "NUMERICO",
                pos: {
                  linea: 2,
                  columna: 14,
                },
              },
              tipo: "BOOLEANO",
              pos: {
                linea: 2,
                columna: 3,
              },
            },
            der: {
              nodo: "Pertenencia",
              expr: {
                nodo: "Identificador",
                nombre: "PAIS_ORIGEN",
                tipo: "CADENA",
                pos: {
                  linea: 2,
                  columna: 33,
                },
              },
              lista: {
                nodo: "Lista",
                valores: [
                  {
                    nodo: "Literal",
                    valor: "VE",
                    tipo_lexico: "CADENA",
                    tipo: "CADENA",
                    pos: {
                      linea: 2,
                      columna: 49,
                    },
                  },
                  {
                    nodo: "Literal",
                    valor: "NG",
                    tipo_lexico: "CADENA",
                    tipo: "CADENA",
                    pos: {
                      linea: 2,
                      columna: 55,
                    },
                  },
                ],
                tipo_esperado: "CADENA",
                pos: {
                  linea: 2,
                  columna: 48,
                },
              },
              tipo: "BOOLEANO",
              pos: {
                linea: 2,
                columna: 33,
              },
            },
            tipo: "BOOLEANO",
            pos: {
              linea: 2,
              columna: 3,
            },
          },
          pos: {
            linea: 2,
            columna: 0,
          },
        },
      ],
      pos: {
        linea: 1,
        columna: 0,
      },
    },
    tabla_simbolos: [
      {
        identificador: "MONTO_TX",
        tipo: "NUMERICO",
        columna_sql: "monto_tx",
        dominio: "mayor o igual a 0",
        descripcion: "Monto de la transacción (S/)",
      },
      {
        identificador: "PROMEDIO_30D",
        tipo: "NUMERICO",
        columna_sql: "promedio_30d",
        dominio: "mayor o igual a 0",
        descripcion: "Monto promedio del cliente en 30 días",
      },
      {
        identificador: "MONEDA",
        tipo: "CADENA",
        columna_sql: "moneda",
        dominio: "uno de 'PEN', 'USD'",
        descripcion: "Moneda de la transacción",
      },
      {
        identificador: "PAIS_ORIGEN",
        tipo: "CADENA",
        columna_sql: "pais_origen",
        dominio: "abierto",
        descripcion: "País o categoría de origen",
      },
      {
        identificador: "CANAL",
        tipo: "CADENA",
        columna_sql: "canal",
        dominio: "uno de 'WEB', 'APP', 'POS', 'QR'",
        descripcion: "Canal de pago",
      },
      {
        identificador: "HORA_TX",
        tipo: "NUMERICO",
        columna_sql: "hora_tx",
        dominio: "entre 0 y 23",
        descripcion: "Hora de la transacción",
      },
      {
        identificador: "INTENTOS_1H",
        tipo: "NUMERICO",
        columna_sql: "intentos_1h",
        dominio: "mayor o igual a 0",
        descripcion: "Intentos de pago en la última hora",
      },
      {
        identificador: "SCORE_DISPOSITIVO",
        tipo: "NUMERICO",
        columna_sql: "score_dispositivo",
        dominio: "entre 0 y 100",
        descripcion: "Confianza del dispositivo",
      },
      {
        identificador: "ES_TARJETA_NUEVA",
        tipo: "BOOLEANO",
        columna_sql: "es_tarjeta_nueva",
        dominio: "uno de VERDADERO, FALSO",
        descripcion: "Tarjeta registrada hace menos de 7 días",
      },
      {
        identificador: "ES_INTERNACIONAL",
        tipo: "BOOLEANO",
        columna_sql: "es_internacional",
        dominio: "uno de VERDADERO, FALSO",
        descripcion: "Tarjeta emitida fuera del Perú",
      },
    ],
    diagnosticos: [],
    traducciones: {
      sql: "-- Generado por CENTINELA a partir de reglas.cnl\nCREATE OR ALTER VIEW dsl.v_decision_antifraude AS\nSELECT t.tx_id,\n  CASE\n    WHEN (t.monto_tx > t.promedio_30d * 3) AND (t.pais_origen IN (N'VE', N'NG'))\n      THEN N'BLOQUEAR'   -- 'Monto atipico extranjero' (prioridad 1)\n    ELSE N'PERMITIR'\n  END AS decision\nFROM dbo.transaccion AS t;\n",
      python:
        'def evaluar(tx: dict) -> str:\n    # \'Monto atipico extranjero\' (prioridad 1)\n    if (tx["monto_tx"] > tx["promedio_30d"] * 3) and (tx["pais_origen"] in ("VE", "NG")):\n        return "BLOQUEAR"\n    return "PERMITIR"\n',
      json: '{\n  "nodo": "Programa",\n  "reglas": [\n    {\n      "nodo": "Regla",\n      "nombre": "Monto atipico extranjero",\n      "prioridad": 1,\n      "accion": "BLOQUEAR",\n      "condicion": {\n        "nodo": "OpLogico",\n        "op": "Y",\n        "izq": {\n          "nodo": "Comparacion",\n          "op": ">",\n          "izq": {\n            "nodo": "Identificador",\n            "nombre": "MONTO_TX",\n            "tipo": "NUMERICO",\n            "pos": {\n              "linea": 2,\n              "columna": 3\n            }\n          },\n          "der": {\n            "nodo": "OpAritmetico",\n            "op": "*",\n            "izq": {\n              "nodo": "Identificador",\n              "nombre": "PROMEDIO_30D",\n              "tipo": "NUMERICO",\n              "pos": {\n                "linea": 2,\n                "columna": 14\n              }\n            },\n            "der": {\n              "nodo": "Literal",\n              "valor": 3,\n              "tipo_lexico": "NUMERO",\n              "tipo": "NUMERICO",\n              "pos": {\n                "linea": 2,\n                "columna": 29\n              }\n            },\n            "tipo": "NUMERICO",\n            "pos": {\n              "linea": 2,\n              "columna": 14\n            }\n          },\n          "tipo": "BOOLEANO",\n          "pos": {\n            "linea": 2,\n            "columna": 3\n          }\n        },\n        "der": {\n          "nodo": "Pertenencia",\n          "expr": {\n            "nodo": "Identificador",\n            "nombre": "PAIS_ORIGEN",\n            "tipo": "CADENA",\n            "pos": {\n              "linea": 2,\n              "columna": 33\n            }\n          },\n          "lista": {\n            "nodo": "Lista",\n            "valores": [\n              {\n                "nodo": "Literal",\n                "valor": "VE",\n                "tipo_lexico": "CADENA",\n                "tipo": "CADENA",\n                "pos": {\n                  "linea": 2,\n                  "columna": 49\n                }\n              },\n              {\n                "nodo": "Literal",\n                "valor": "NG",\n                "tipo_lexico": "CADENA",\n                "tipo": "CADENA",\n                "pos": {\n                  "linea": 2,\n                  "columna": 55\n                }\n              }\n            ],\n            "tipo_esperado": "CADENA",\n            "pos": {\n              "linea": 2,\n              "columna": 48\n            }\n          },\n          "tipo": "BOOLEANO",\n          "pos": {\n            "linea": 2,\n            "columna": 33\n          }\n        },\n        "tipo": "BOOLEANO",\n        "pos": {\n          "linea": 2,\n          "columna": 3\n        }\n      },\n      "pos": {\n        "linea": 2,\n        "columna": 0\n      }\n    }\n  ],\n  "pos": {\n    "linea": 1,\n    "columna": 0\n  }\n}\n',
    },
    tiempos_ms: {
      lexico: 2.6932000182569027,
      sintactico: 2.2962000221014023,
      ast: 0.14319998444989324,
      semantico: 0.11149997590109706,
      traduccion: 0.26139995316043496,
      total: 5.543200008105487,
    },
    compilacion_id: 0,
  },
  casos: {
    L01: "SI MONTO_TX > 50$0 ENTONCES BLOQUEAR",
    S02: "SI MONTO_TX > 5000 ENTONCES",
    E02: "SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR",
  },
  diagnosticosCasos: {
    L01: [
      {
        codigo: "LEX001",
        fase: "LEXICO",
        severidad: "ERROR",
        linea: 1,
        columna: 16,
        mensaje: "el símbolo '$' no pertenece al lenguaje.",
        sugerencia: "Elimínelo o escríbalo entre comillas.",
        detalle_tecnico: null,
      },
    ],
    S02: [
      {
        codigo: "SIN002",
        fase: "SINTACTICO",
        severidad: "ERROR",
        linea: 1,
        columna: 27,
        mensaje: "la regla debe terminar con BLOQUEAR, PERMITIR o REVISAR.",
        sugerencia: null,
        detalle_tecnico: "missing {'BLOQUEAR', 'PERMITIR', 'REVISAR'} at '<EOF>'",
      },
    ],
    E02: [
      {
        codigo: "SEM002",
        fase: "SEMANTICO",
        severidad: "ERROR",
        linea: 1,
        columna: 3,
        mensaje: "PAIS_ORIGEN es un texto y no puede compararse con el número 5000.",
        sugerencia: "Compare valores del mismo tipo: número con número, texto con texto.",
        detalle_tecnico: null,
      },
    ],
  },
  advertencia: [
    {
      codigo: "SEM009",
      fase: "SEMANTICO",
      severidad: "ADVERTENCIA",
      linea: 1,
      columna: 3,
      mensaje: "la condición sobre MONTO_TX nunca se cumple.",
      sugerencia: "Revise los límites de la condición.",
      detalle_tecnico: null,
    },
  ],
  gramatica: {
    V: [
      "PROGRAMA",
      "REGLA",
      "CABECERA",
      "CONDICION",
      "TERMINO_LOGICO",
      "FACTOR_LOGICO",
      "COMPARACION",
      "LISTA",
      "VALORES",
      "EXPR_ARIT",
      "TERMINO",
      "FACTOR",
      "VALOR",
      "ACCION",
    ],
    T: [
      "PR_REGLA",
      "PRIORIDAD",
      "SI",
      "ENTONCES",
      "BLOQUEAR",
      "PERMITIR",
      "REVISAR",
      "OP_AND",
      "OP_OR",
      "OP_NOT",
      "EN",
      "BOOLEANO",
      "OP_RELACIONAL",
      "OP_SUMA",
      "OP_MULT",
      "PAR_IZQ",
      "PAR_DER",
      "COR_IZQ",
      "COR_DER",
      "COMA",
      "DOS_PUNTOS",
      "IDENTIFICADOR",
      "NUMERO",
      "CADENA",
    ],
    P: [
      {
        cabeza: "PROGRAMA",
        alternativas: [["REGLA", "PROGRAMA"], ["REGLA"]],
        texto: "PROGRAMA → REGLA PROGRAMA | REGLA",
      },
      {
        cabeza: "REGLA",
        alternativas: [
          ["CABECERA", "SI", "CONDICION", "ENTONCES", "ACCION"],
          ["SI", "CONDICION", "ENTONCES", "ACCION"],
        ],
        texto: "REGLA → CABECERA SI CONDICION ENTONCES ACCION | SI CONDICION ENTONCES ACCION",
      },
      {
        cabeza: "CABECERA",
        alternativas: [
          ["PR_REGLA", "CADENA", "PRIORIDAD", "NUMERO", "DOS_PUNTOS"],
          ["PR_REGLA", "CADENA", "DOS_PUNTOS"],
        ],
        texto:
          "CABECERA → PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS | PR_REGLA CADENA DOS_PUNTOS",
      },
      {
        cabeza: "CONDICION",
        alternativas: [["CONDICION", "OP_OR", "TERMINO_LOGICO"], ["TERMINO_LOGICO"]],
        texto: "CONDICION → CONDICION OP_OR TERMINO_LOGICO | TERMINO_LOGICO",
      },
      {
        cabeza: "TERMINO_LOGICO",
        alternativas: [["TERMINO_LOGICO", "OP_AND", "FACTOR_LOGICO"], ["FACTOR_LOGICO"]],
        texto: "TERMINO_LOGICO → TERMINO_LOGICO OP_AND FACTOR_LOGICO | FACTOR_LOGICO",
      },
      {
        cabeza: "FACTOR_LOGICO",
        alternativas: [
          ["OP_NOT", "FACTOR_LOGICO"],
          ["COMPARACION"],
          ["PAR_IZQ", "CONDICION", "PAR_DER"],
        ],
        texto: "FACTOR_LOGICO → OP_NOT FACTOR_LOGICO | COMPARACION | PAR_IZQ CONDICION PAR_DER",
      },
      {
        cabeza: "COMPARACION",
        alternativas: [
          ["EXPR_ARIT", "OP_RELACIONAL", "EXPR_ARIT"],
          ["EXPR_ARIT", "EN", "LISTA"],
        ],
        texto: "COMPARACION → EXPR_ARIT OP_RELACIONAL EXPR_ARIT | EXPR_ARIT EN LISTA",
      },
      {
        cabeza: "LISTA",
        alternativas: [["COR_IZQ", "VALORES", "COR_DER"]],
        texto: "LISTA → COR_IZQ VALORES COR_DER",
      },
      {
        cabeza: "VALORES",
        alternativas: [["VALORES", "COMA", "VALOR"], ["VALOR"]],
        texto: "VALORES → VALORES COMA VALOR | VALOR",
      },
      {
        cabeza: "EXPR_ARIT",
        alternativas: [["EXPR_ARIT", "OP_SUMA", "TERMINO"], ["TERMINO"]],
        texto: "EXPR_ARIT → EXPR_ARIT OP_SUMA TERMINO | TERMINO",
      },
      {
        cabeza: "TERMINO",
        alternativas: [["TERMINO", "OP_MULT", "FACTOR"], ["FACTOR"]],
        texto: "TERMINO → TERMINO OP_MULT FACTOR | FACTOR",
      },
      {
        cabeza: "FACTOR",
        alternativas: [["IDENTIFICADOR"], ["VALOR"], ["PAR_IZQ", "EXPR_ARIT", "PAR_DER"]],
        texto: "FACTOR → IDENTIFICADOR | VALOR | PAR_IZQ EXPR_ARIT PAR_DER",
      },
      {
        cabeza: "VALOR",
        alternativas: [["NUMERO"], ["CADENA"], ["BOOLEANO"]],
        texto: "VALOR → NUMERO | CADENA | BOOLEANO",
      },
      {
        cabeza: "ACCION",
        alternativas: [["BLOQUEAR"], ["PERMITIR"], ["REVISAR"]],
        texto: "ACCION → BLOQUEAR | PERMITIR | REVISAR",
      },
    ],
    S: "PROGRAMA",
  },
};
