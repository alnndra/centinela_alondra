# CENTINELA — Contexto completo del proyecto

> **Fuente de verdad** que conecta el documento del Trabajo Final (TF) con el código.
> Se complementa con `docs/DISENO_UI.md` (front) y `docs/PLAN_EJECUCION.md` (orden de construcción).
> Si algo del código contradice este archivo o el documento, **el código está mal** (o hay que actualizar ambos a la vez).

---

## 1. Qué es el proyecto

| Campo | Valor |
|---|---|
| Curso | Compiladores — USIL, Facultad de Ingeniería e IA |
| Estudiante | Trinidad Gamarra, Sebastian Alejandro |
| Título del TF | *Diseño de un DSL con verificación sintáctica y semántica para reducir errores en reglas antifraude de pasarelas de pago peruanas* |
| Nombre de la solución | **CENTINELA** (compilador/transpilador del DSL) |
| Extensión de archivos fuente | `.cnl` |
| Naturaleza | **Transpilador**: DSL (alto nivel) → T-SQL (SQL Server), Python y JSON |
| Metodología | Cascada (Waterfall): Análisis → Diseño → Desarrollo → Pruebas |

**Problema.** Los analistas antifraude no pueden escribir reglas de bloqueo de forma segura: hoy se codifican a mano en SQL/Java/Python o se delegan a modelos de ML poco explicables. Reglas mal formadas (tipos incompatibles, campos inexistentes, sintaxis rota) llegan a producción.

**Solución.** Un DSL en español con analizador **léxico + sintáctico (ANTLR 4) + semántico (tabla de símbolos y tipos)** que rechaza la regla antes del despliegue y, si es correcta, la traduce a T-SQL/Python/JSON y la registra en SQL Server para el motor de autorización.

### Objetivos (deben poder medirse con el código)

- **OG:** Desarrollar un DSL con verificación sintáctica y semántica para reducir los errores en las reglas antifraude redactadas por analistas de pasarelas de pago peruanas, 2026.
- **OE1:** ER + AFND + AFD que reconozcan el **100 %** de las categorías léxicas (24 tokens).
- **OE2:** Tokens y GLC no ambigua que derive el **100 %** de reglas válidas.
- **OE3:** Lexer y parser con ANTLR 4, analizando cada regla en **< 10 ms (p95)**.
- **OE4:** Analizador semántico que detecte el **100 %** de errores semánticos del corpus.
- **OE5:** Pruebas automatizadas que rechacen el **100 %** de reglas inválidas; traducción SQL ≡ Python.

---

## 2. Reglas de oro (trazabilidad documento ↔ código)

1. **Los nombres no se inventan.** Tokens, no terminales, nodos del AST, códigos de error, campos del catálogo y endpoints son exactamente los de este archivo.
2. **La gramática vive en `grammar/*.g4`.** El código en `src/centinela/frontend/generated/` se **genera**, nunca se edita a mano.
3. **El núcleo no conoce la infraestructura.** `domain`, `frontend`, `semantic`, `backend`, `runtime` no importan nada de `api`, `infrastructure` ni `web`.
4. **Un solo contrato de salida:** `CompilationResult`. La API, la CLI, el PDF y las pruebas consumen ese objeto; nada recalcula por su cuenta.
5. **Todo diagnóstico tiene código** (`LEXxxx`, `SINxxx`, `SEMxxx`), línea, columna (base 0), mensaje en lenguaje de negocio y sugerencia.
6. **Pruebas doradas (golden):** la salida de la regla de referencia (tokens, derivación, SQL, Python) debe coincidir carácter por carácter con la sección 9.
7. **Las métricas del documento salen del código:** el script `scripts/metricas.py` produce `reports/metricas.json` con los valores que van a la sección *Resultados* del TF.

---

## 3. Especificación léxica (Parte 1 — Modelar)

### 3.1 Alfabeto

- Σ (v1) = { a–z, A–Z, 0–9, `_`, `.`, `>`, `<`, `=`, `!`, `(`, `)`, `,`, espacio, `'` }
- Σ₂ (v2) = Σ ∪ { `+`, `-`, `*`, `/`, `[`, `]`, `:`, `#`, tabulación, salto de línea } + cualquier carácter imprimible **dentro** de un literal CADENA.
- Identificadores y palabras reservadas **solo en MAYÚSCULAS**. Minúsculas solo dentro de `'…'`.

### 3.2 Tokens agrupadores y lexemas (corrección del docente)

Un **token es un agrupador** (categoría léxica) y cada palabra o símbolo concreto es un **lexema**:
`SI` no es un token, es un lexema de PALABRA_RESERVADA; `>` y `>=` son lexemas del mismo token
OP_RELACIONAL. La fuente de verdad es `src/centinela/domain/categorias.py` (la web la replica en
`web/src/lib/lenguaje.ts`). La fase léxica entrega cada lexema con su agrupador.

| Token (agrupador) | Lexemas | Notación regex | Lenguaje | Notación por conjuntos |
|---|---|---|---|---|
| PALABRA_RESERVADA | REGLA, PRIORIDAD, SI, ENTONCES, EN | `REGLA\|PRIORIDAD\|SI\|ENTONCES\|EN` | PR = {REGLA, PRIORIDAD, SI, ENTONCES, EN} | PR |
| ACCION | BLOQUEAR, PERMITIR, REVISAR | `BLOQUEAR\|PERMITIR\|REVISAR` | AC = {BLOQUEAR, PERMITIR, REVISAR} | AC |
| OP_LOGICO | Y, O, NO | `Y\|O\|NO` | LG = {Y, O, NO} | LG |
| OP_RELACIONAL | >, <, >=, <=, ==, != | `>=\|<=\|==\|!=\|>\|<` | M = {>, <} · I = {=} · A = {!} | M I? ∪ (I ∪ A) I |
| OP_ARITMETICO | +, -, *, / | `[+\-*/]` | AR = {+, -, *, /} | AR |
| DELIMITADOR | ( ) [ ] , : | `[()\[\],:]` | S = {(, ), [, ], ,, :} | S |
| IDENTIFICADOR | MONTO_TX, PAIS_ORIGEN, … (campos del catálogo) | `[A-Z_][A-Z0-9_]*` | L = {A, …, Z, _} · D = {0, …, 9} | L (L ∪ D)* |
| NUMERO | 5000, 3, 250.50, … | `[0-9]+(\.[0-9]+)?` | D = {0, …, 9} · P = {.} | D⁺ (P D⁺)? |
| CADENA | 'VE', 'NG', 'WEB', … | `'[^'\r\n]*'` | C = {'} · T = Σ − {', \r, \n} | C T* C |
| BOOLEANO | VERDADERO, FALSO | `VERDADERO\|FALSO` | B = {VERDADERO, FALSO} | B |

Se descartan COMENTARIO (`#[^\r\n]*`) y ESPACIO (`[ \t\r\n]+`); ERROR_LEXICO (`.`) es un error.
Desempate: coincidencia más larga; ante empate gana la palabra reservada (declarada antes que IDENTIFICADOR).

**Nota de implementación.** Dentro de ANTLR el lexer conserva un tipo por palabra (`SI`,
`ENTONCES`, `OP_AND`, `PAR_IZQ`, …) porque el parser necesita distinguirlas; esos tipos son
internos y los terminales de G (§4.1) los siguen usando. Lo que la app muestra como *token* es
siempre el agrupador.

### 3.3 Autómatas (2.1.1 Máquinas abstractas)

Un autómata por cada token agrupador, construido como **AFND a partir de su ER** y convertido a
**AFD** por construcción de subconjuntos, **sin minimizar** (corrección del docente: no se reduce
ningún estado; cada estado del AFD es un conjunto de estados del AFND y la app muestra esa
correspondencia). Para los tokens que son una unión de
lexemas (PALABRA_RESERVADA, ACCION, OP_LOGICO, OP_RELACIONAL, OP_ARITMETICO, DELIMITADOR,
BOOLEANO) el AFND es el de Thompson: `q0` con una transición ε al inicio de cada lexema y una
cadena de estados por carácter. IDENTIFICADOR, NUMERO y CADENA tienen su AFND con ε escrito a mano.

| Id | Token | AFND | AFD |
|---|---|---|---|
| `palabra_reservada` … `booleano` | uno por agrupador | Thompson desde la unión de lexemas | subconjuntos (sin minimizar) |
| `identificador` | IDENTIFICADOR | q0 –[A-Z_]→ q1 –ε→ q2 –[A-Z0-9_]→ q2 –ε→ q3* | q0 –[A-Z_]→ q1*; q1 –[A-Z0-9_]→ q2*; q2 –[A-Z0-9_]→ q2; q0 –dígito/otro→ qe (q1 = {q1,q2,q3}, q2 = {q2,q3}) |
| `numero` | NUMERO | q0–d→q1; q1–d→q1; q1–ε→q4*; q1–'.'→q2–d→q3; q3–d→q3; q3–ε→q4* | q0–d→q1*; q1–d→q1; q1–'.'→q2; q2–d→q3*; q3–d→q3; q0,q2–otro→qe |
| `cadena` | CADENA | q0–'→q1–ε→q2; q2–[^'\n]→q2; q2–'→q3* | q0–'→q1; q1–'→q2*; q1–[^'\n]→q3; q3–[^'\n]→q3; q3–'→q2*; –\n→qe (LEX002) |

También se conservan los autómatas de ejercicio `solo_numeros`, `solo_minusculas`,
`solo_mayusculas` y `letras` (no son tokens del lenguaje; la galería los muestra aparte). Están
**copiados de la hoja del docente** «5 Tips proyecto Compiladores» (láminas 17–19):

| Id | AFND (hoja) | AFD (hoja) |
|---|---|---|
| `solo_numeros` | q0 –0…9→ q1 (ciclo 0…9) –ε→ q2*, ε en q2 | q0 –0…9→ q1*, ciclo 0…9 |
| `solo_minusculas` / `solo_mayusculas` | q0 ↺ –λ→ q1* ↺ –λ→ q2 ↺ (a…z / A…Z) | q0 –a…z→ q1*, ciclo (sin el bucle en q0 de la hoja, que lo haría no determinista) |
| `letras` | q0 –ε→ q1 … q52*, cada uno con el ciclo de su letra | q0 –a…z, A…Z→ q1*, ciclo |

Cada autómata se presenta como en la hoja: título «AFND/AFD de la ER», Σ, recuadro **Estados**
(Q, inicial, aceptación, leyenda no aceptación/aceptación), tabla **Desde | Símbolo | Hacia** y la
frase «Acepta…»; flechas rotuladas «a, b, c, …, z»; aceptación en verde con doble círculo.

La app muestra para cada token, como en la hoja del docente, **AFND → AFD** con su **gráfico** y su
**tabla de transiciones** (la del AFND con conjuntos de estados y columna ε).

Para cada AFD la app genera la **tabla de transiciones** δ(q, σ) (filas = estados, columnas = clases de símbolo) y debe poder **simular** una cadena paso a paso (lista de estados visitados → acepta/rechaza). El AFD se obtiene del AFND por **construcción de subconjuntos** (implementarla en `domain/automata.py` y testear que `{q0}→q0`, `{q0,q1}→q1`).

---

## 4. Especificación sintáctica (Parte 2 — Analizar)

### 4.1 G = (V, T, P, S)

- **V** = { PROGRAMA, REGLA, CABECERA, CONDICION, TERMINO_LOGICO, FACTOR_LOGICO, COMPARACION, LISTA, VALORES, EXPR_ARIT, TERMINO, FACTOR, VALOR, ACCION }
- **T** = los 24 tokens de 3.2
- **S** = PROGRAMA
- **P** (BNF, igual que en el TF):

```
PROGRAMA       → REGLA PROGRAMA | REGLA
REGLA          → CABECERA SI CONDICION ENTONCES ACCION | SI CONDICION ENTONCES ACCION
CABECERA       → PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS | PR_REGLA CADENA DOS_PUNTOS
CONDICION      → CONDICION OP_OR TERMINO_LOGICO | TERMINO_LOGICO
TERMINO_LOGICO → TERMINO_LOGICO OP_AND FACTOR_LOGICO | FACTOR_LOGICO
FACTOR_LOGICO  → OP_NOT FACTOR_LOGICO | COMPARACION | PAR_IZQ CONDICION PAR_DER
COMPARACION    → EXPR_ARIT OP_RELACIONAL EXPR_ARIT | EXPR_ARIT EN LISTA
LISTA          → COR_IZQ VALORES COR_DER
VALORES        → VALORES COMA VALOR | VALOR
EXPR_ARIT      → EXPR_ARIT OP_SUMA TERMINO | TERMINO
TERMINO        → TERMINO OP_MULT FACTOR | FACTOR
FACTOR         → IDENTIFICADOR | VALOR | PAR_IZQ EXPR_ARIT PAR_DER
VALOR          → NUMERO | CADENA | BOOLEANO
ACCION         → BLOQUEAR | PERMITIR | REVISAR
```

Precedencia (mayor → menor): `()` · `* /` · `+ -` · relacionales y `EN` · `NO` · `Y` · `O`. Asociatividad izquierda.

### 4.2 Especificación ANTLR (ya validada con ANTLR 4.13.2, sin conflictos)

Los archivos están en `grammar/AntifraudeLexer.g4` y `grammar/AntifraudeParser.g4` (se entregan junto a este archivo). Correspondencia obligatoria:

| No terminal | Regla ANTLR | Nodo AST (`domain/ast.py`) |
|---|---|---|
| PROGRAMA | `programa` | `Programa(reglas)` |
| REGLA + CABECERA | `regla`, `cabecera` | `Regla(nombre, prioridad, condicion, accion, pos)` |
| CONDICION | `condicion` | `OpLogico(op='O', izq, der)` |
| TERMINO_LOGICO | `terminoLogico` | `OpLogico(op='Y', izq, der)` |
| FACTOR_LOGICO | `factorLogico` (#negacion/#factorComparacion/#agrupacion) | `Negacion(expr)` |
| COMPARACION | `comparacion` (#comparacionRelacional/#pertenencia) | `Comparacion(op, izq, der)` / `Pertenencia(expr, lista)` |
| LISTA/VALORES | `lista` | `Lista(valores)` |
| EXPR_ARIT / TERMINO | `exprArit` / `termino` | `OpAritmetico(op, izq, der)` (encadenado a la izquierda) |
| FACTOR | `factor` (#factorIdentificador/#factorValor/#factorAgrupado) | `Identificador(nombre)` / `Literal` |
| VALOR | `valor` | `Literal(valor, tipo_lexico)` |
| ACCION | `accion` | `Accion` (Enum: BLOQUEAR, PERMITIR, REVISAR) |

Todos los nodos llevan `pos: Posicion(linea, columna)` y un campo mutable `tipo: TipoDato | None` que llena el semántico (AST anotado = árbol semántico).

### 4.3 Derivación más a la izquierda (la app la genera)

`visualization/derivacion.py` recorre el **árbol sintáctico de ANTLR** y produce la derivación más a la izquierda en **estilo BNF** (como el TF): una regla EBNF con repeticiones `X (op X)*` se expande por la izquierda: `R ⇒ R op Xn ⇒ … ⇒ X1 op X2 … op Xn`. Mostrar nombres de token (no lexemas). Debe reproducir exactamente la derivación del TF (sección 9.2).

---

## 5. Especificación semántica

### 5.1 Tabla de símbolos = catálogo de campos (tabla `campo_catalogo` + semilla)

| Identificador | Tipo | Columna SQL | Dominio |
|---|---|---|---|
| MONTO_TX | NUMERICO | monto_tx | ≥ 0 |
| PROMEDIO_30D | NUMERICO | promedio_30d | ≥ 0 |
| MONEDA | CADENA | moneda | {'PEN','USD'} |
| PAIS_ORIGEN | CADENA | pais_origen | abierto (ISO o categoría, p. ej. 'ALTO_RIESGO') |
| CANAL | CADENA | canal | {'WEB','APP','POS','QR'} |
| HORA_TX | NUMERICO | hora_tx | [0, 23] |
| INTENTOS_1H | NUMERICO | intentos_1h | ≥ 0 |
| SCORE_DISPOSITIVO | NUMERICO | score_dispositivo | [0, 100] |
| ES_TARJETA_NUEVA | BOOLEANO | es_tarjeta_nueva | {VERDADERO, FALSO} |
| ES_INTERNACIONAL | BOOLEANO | es_internacional | {VERDADERO, FALSO} |

`TipoDato = NUMERICO | CADENA | BOOLEANO`. Dominio modelado como `RangoNumerico(min, max)` | `Enumeracion(valores)` | `Abierto`.

### 5.2 Reglas semánticas (códigos exactos)

| Código | Sev. | Regla | Ejemplo inválido |
|---|---|---|---|
| SEM001 | Error | Identificador debe existir en la TS | `MONTO_TOTAL > 100` |
| SEM002 | Error | Operandos de comparación del mismo tipo | `PAIS_ORIGEN == 5000` |
| SEM003 | Error | `> < >= <=` solo NUMERICO | `CANAL > 'WEB'` |
| SEM004 | Error | `+ - * /` solo NUMERICO | `PAIS_ORIGEN * 2 > 1` |
| SEM005 | Error | Elementos de `EN [..]` del tipo del operando izquierdo | `CANAL EN ['WEB', 3]` |
| SEM006 | Error | División entre literal 0 | `MONTO_TX / 0 > 1` |
| SEM007 | Error | Literal comparado con campo fuera de su dominio | `HORA_TX > 25`, `CANAL == 'FAX'` |
| SEM008 | Error | Nombre de regla único en el programa | dos `REGLA 'R1'` |
| SEM009 | Advertencia | Condición contradictoria sobre un mismo campo (conjunción Y de intervalos vacía) | `MONTO_TX > 100 Y MONTO_TX < 50` |
| SEM010 | Advertencia | Misma prioridad con acciones distintas | `PRIORIDAD 1` en BLOQUEAR y PERMITIR |

Las **advertencias no impiden** compilar ni activar; los **errores sí**.

### 5.3 Atributos (definición dirigida por la sintaxis)

- **Sintetizado `tipo` (↑):** Identificador → TS; Literal → por token; OpAritmetico → NUMERICO si ambos NUMERICO (si no SEM004); Comparacion/Pertenencia/OpLogico/Negacion → BOOLEANO.
- **Heredado `tipo_esperado` (↓):** de la expresión izquierda de `EN` hacia cada elemento de `Lista` (SEM005).
- Implementación: `semantic/type_checker.py` (Visitor sobre el AST) + `semantic/checks/` (una clase por SEM, registradas en una lista; patrón Strategy) + `semantic/symbol_table.py`.
- Si hay errores LEX/SIN **no** se ejecuta el semántico ni la traducción.

---

## 6. Diagnósticos

```python
@dataclass(frozen=True)
class Diagnostico:
    codigo: str          # LEX001 | LEX002 | SIN001 | SIN002 | SIN003 | SEM001..SEM010
    fase: Fase           # LEXICO | SINTACTICO | SEMANTICO
    severidad: Severidad # ERROR | ADVERTENCIA
    linea: int           # base 1
    columna: int         # base 0 (convención ANTLR)
    mensaje: str         # lenguaje de negocio, en español
    sugerencia: str | None
```

| Código | Cuándo |
|---|---|
| LEX001 | Token `ERROR_LEXICO` distinto de `'` |
| LEX002 | Token `ERROR_LEXICO` cuyo texto es `'` (cadena sin cerrar) |
| SIN001 | Token inesperado (caso general) |
| SIN002 | Falta la acción (se esperaba BLOQUEAR/PERMITIR/REVISAR) |
| SIN003 | Falta `)` o `]` |

Mensajes: ver tabla "Diseño del manejo de errores" del TF. Nunca mostrar el mensaje crudo de ANTLR al analista (guardarlo en un campo `detalle_tecnico`).

---

## 7. Traducción (transpilador)

### 7.1 Reglas

| DSL | T-SQL | Python |
|---|---|---|
| `A O B` | `(A) OR (B)` | `(A) or (B)` |
| `A Y B` | `(A) AND (B)` | `(A) and (B)` |
| `NO A` | `NOT (A)` | `not (A)` |
| `==` / `!=` | `=` / `<>` | `==` / `!=` |
| `X EN ['A','B']` | `X IN (N'A', N'B')` | `X in ("A", "B")` |
| `IDENTIFICADOR` | `t.<columna_sql>` | `tx["<columna_sql>"]` |
| `'texto'` | `N'texto'` (escapar `'` → `''`) | `"texto"` (usar `repr`/json) |
| `VERDADERO/FALSO` | `1/0` | `True/False` |
| regla | `WHEN cond THEN N'ACCION'` | `if cond: return "ACCION"` |
| programa | `CASE … ELSE N'PERMITIR' END` | `def evaluar(tx: dict) -> str` |

**Orden de evaluación:** `(prioridad asc, None al final)`, luego severidad (BLOQUEAR > REVISAR > PERMITIR), luego orden de aparición. Primera que se cumple decide; si ninguna → PERMITIR.

**Seguridad (RNF6):** el SQL se arma solo desde el AST validado; identificadores salen del catálogo (lista blanca) y literales se escapan. El Python generado es un **artefacto** para mostrar/descargar: la simulación usa `runtime/evaluator.py` (intérprete del AST), **nunca `exec`/`eval`**.

### 7.2 JSON

Serializa el AST anotado: `{"nodo": "Regla", "nombre": "...", "prioridad": 1, "accion": "BLOQUEAR", "condicion": {...}, "pos": {"linea": 2, "columna": 0}}`; cada expresión incluye `"tipo"` (NUMERICO/CADENA/BOOLEANO).

---

## 8. Arquitectura y estructura de carpetas

```
centinela/
├─ grammar/                     AntifraudeLexer.g4, AntifraudeParser.g4
├─ scripts/                     generar_parser.(ps1|sh), metricas.py, seed_transacciones.py
├─ src/centinela/
│  ├─ domain/                   ast.py, tipos.py, diagnosticos.py, catalogo.py, automata.py, resultado.py (CompilationResult)
│  ├─ frontend/                 generated/ (ANTLR), lexer.py, parser.py, error_listener.py, ast_builder.py
│  ├─ semantic/                 symbol_table.py, type_checker.py, analyzer.py, checks/ (sem001.py … sem010.py)
│  ├─ backend/                  base.py (Protocol Traductor), sql_server.py, python_gen.py, json_gen.py, orden.py
│  ├─ runtime/                  evaluator.py
│  ├─ pipeline/                 compiler.py (Compilador), servicios/ (reglas.py, simulacion.py, reportes.py, metricas.py)
│  ├─ infrastructure/
│  │  ├─ db/                    models.py, session.py, repositories/, migrations/ (Alembic)
│  │  ├─ visualization/         automatas.py, arboles.py, derivacion.py, gramatica.py
│  │  └─ reporting/             pdf_report.py
│  ├─ api/                      main.py, deps.py, schemas.py, routers/ (compilar, reglas, automatas, gramatica, simulaciones, dashboard, reportes)
│  ├─ cli/                      main.py (Typer)
│  └─ config.py                 pydantic-settings (.env)
├─ web/                         React + TS + Vite (Monaco, Recharts)
├─ tests/
│  ├─ corpus/validas/*.cnl  corpus/invalidas/{lexicas,sintacticas,semanticas}/*.cnl
│  ├─ unit/  integration/  perf/  e2e/ (Selenium)  golden/
│  └─ postman/centinela.postman_collection.json
├─ docker-compose.yml           sqlserver, api, web, sonarqube
├─ .vscode/                     settings.json, launch.json, tasks.json, extensions.json
├─ docs/                       CONTEXTO_PROYECTO.md, PLAN_EJECUCION.md, DISENO_UI.md, referencia/, capturas/, evidencias.md
├─ ejemplos/                    referencia.cnl, v1.cnl, error_semantico.cnl
├─ reports/                     metricas.json, newman.html, cobertura (no versionado)
├─ CLAUDE.md  PROGRESO.md  LEEME_PRIMERO.md
├─ pyproject.toml  .env.example  sonar-project.properties  README.md
```

Dependencias permitidas: `domain` ← `frontend` ← `semantic` ← `backend`/`runtime` ← `pipeline` ← `api`/`cli`. `infrastructure` es usada por `pipeline/servicios` mediante interfaces (Protocols) definidas en `pipeline`. Verificar con `import-linter`.

### 8.1 CompilationResult (contrato único)

```python
@dataclass
class CompilationResult:
    codigo_fuente: str
    exitosa: bool                       # sin diagnósticos de severidad ERROR
    tokens: list[TokenInfo]             # (indice, lexema, token, linea, columna)
    arbol_sintactico: NodoArbol | None  # árbol concreto serializable (para dibujar)
    derivacion: list[str]               # pasos BNF más a la izquierda (primera regla)
    ast: Programa | None
    tabla_simbolos: list[Simbolo]
    diagnosticos: list[Diagnostico]
    traducciones: dict[str, str]        # {"sql": ..., "python": ..., "json": ...}
    tiempos_ms: dict[str, float]        # {"lexico", "sintactico", "ast", "semantico", "traduccion", "total"}
```

---

## 9. Casos dorados (deben coincidir con el TF)

### 9.1 Regla de referencia

```
REGLA 'Monto atipico extranjero' PRIORIDAD 1:
SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR
```

T-SQL esperado:

```sql
-- Generado por CENTINELA a partir de reglas.cnl
CREATE OR ALTER VIEW dsl.v_decision_antifraude AS
SELECT t.tx_id,
  CASE
    WHEN (t.monto_tx > t.promedio_30d * 3) AND (t.pais_origen IN (N'VE', N'NG'))
      THEN N'BLOQUEAR'   -- 'Monto atipico extranjero' (prioridad 1)
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
```

Python esperado:

```python
def evaluar(tx: dict) -> str:
    # 'Monto atipico extranjero' (prioridad 1)
    if (tx["monto_tx"] > tx["promedio_30d"] * 3) and (tx["pais_origen"] in ("VE", "NG")):
        return "BLOQUEAR"
    return "PERMITIR"
```

Árbol semántico esperado (Figura 15 del TF): `Regla{nombre, prioridad=1}` → `OpLogico Y:BOOLEANO` → [`Comparacion >:BOOLEANO` → (`MONTO_TX:NUMERICO`, `OpAritmetico *:NUMERICO` → (`PROMEDIO_30D:NUMERICO`, `3:NUMERICO`)), `Pertenencia EN:BOOLEANO` → (`PAIS_ORIGEN:CADENA`, `Lista[tipo_esperado=CADENA]` → ('VE','NG'))]; acción BLOQUEAR.

### 9.2 Derivación esperada para `SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR`

```
PROGRAMA ⇒ REGLA
⇒ SI CONDICION ENTONCES ACCION
⇒ SI TERMINO_LOGICO ENTONCES ACCION
⇒ SI FACTOR_LOGICO ENTONCES ACCION
⇒ SI COMPARACION ENTONCES ACCION
⇒ SI EXPR_ARIT OP_RELACIONAL EXPR_ARIT ENTONCES ACCION
⇒ SI TERMINO OP_RELACIONAL EXPR_ARIT ENTONCES ACCION
⇒ SI FACTOR OP_RELACIONAL EXPR_ARIT ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL EXPR_ARIT ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL TERMINO ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL TERMINO OP_MULT FACTOR ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL FACTOR OP_MULT FACTOR ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT FACTOR ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT VALOR ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO ENTONCES ACCION
⇒ SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO ENTONCES REVISAR
```

### 9.3 Regla del avance 1 (compatibilidad v1)

`SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR` → válida; tabla de tokens: SI/SI, MONTO_TX/IDENTIFICADOR, >/OP_RELACIONAL, 5000/NUMERO, Y/OP_AND, PAIS_ORIGEN/IDENTIFICADOR, ==/OP_RELACIONAL, 'ALTO_RIESGO'/CADENA, ENTONCES/ENTONCES, BLOQUEAR/BLOQUEAR.
*(En el TF v1 las palabras reservadas aparecen como PALABRA_CLAVE; en la UI mostrar una columna extra "Categoría v1" = PALABRA_CLAVE para SI/ENTONCES/BLOQUEAR/PERMITIR/REVISAR.)*

---

## 10. API REST (FastAPI, prefijo `/api/v1`)

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/compilar` | body `{codigo, objetivos?: ["sql","python","json"]}` → `CompilationResult` (JSON) + `compilacion_id`; `objetivos: []` = solo análisis (validación en vivo del editor), no se registra y devuelve `compilacion_id: null` |
| POST | `/compilar/archivo` | multipart `.cnl` (≤ 1 MB) → igual |
| GET | `/automatas` | lista de autómatas disponibles |
| GET | `/automatas/{id}?formato=svg\|json` | AFND/AFD, tabla de transiciones |
| POST | `/automatas/{id}/simular` | `{cadena}` → pasos y aceptación |
| GET | `/gramatica` | G = (V, T, P, S) |
| GET/POST/PUT/DELETE | `/reglas[/{id}]` | CRUD (DELETE = desactivar lógico) |
| POST | `/reglas/{id}/activar` | 409 si la última compilación tiene errores |
| POST | `/simulaciones` | `{n_transacciones=10000, semilla=42}` → resumen + `muestra` (hasta 20 transacciones con su decisión y la regla aplicada) |
| GET | `/dashboard/metricas` | compilaciones ok/error, errores por fase/código, decisiones de la última simulación + `simulacion_fecha` (son una foto de ese momento), latencia p50/p95 |
| GET | `/reportes/compilacion/{id}.pdf` | reporte PDF |
| GET | `/compilaciones?regla_id=&limite=50` | historial de compilaciones (más recientes primero; `limite` 1–500) para Reglas, Reportes y Dashboard |
| GET | `/arboles/{compilacion_id}/{sintactico\|semantico}.svg` | SVG |

---

## 11. Base de datos (SQL Server 2022, esquema `dbo` + vista en `dsl`)

Tablas (Figura 18 del TF): `campo_catalogo`, `regla`, `compilacion`, `diagnostico`, `transaccion`, `decision` (columnas exactas en la figura / sección 5.1). `regla.estado ∈ {BORRADOR, COMPILADA, ACTIVA, INACTIVA}`. Migraciones con Alembic. Para pruebas unitarias se permite SQLite en memoria; las pruebas `@pytest.mark.sqlserver` corren contra el contenedor.

---

## 12. Interfaz (debe cumplir los Tips del docente)

> Diseño visual, componentes, pantallas y criterios de aceptación: **`docs/DISENO_UI.md`**. Referencia: `docs/referencia/prototipo_ui.png` (Figura 19 del TF).

- **A) Caso:** explicación breve del proceso léxico/sintáctico/semántico; ingreso por **carga de archivo .cnl**, **editor Monaco** (resaltado del DSL) o **constructor visual con botones** ("+ Campo", "+ Comparación", "+ Y/O", acciones) que genera el texto DSL (el operario no escribe).
- **B) Resultado:** pestañas T-SQL / Python / JSON, estado de compilación, botón **Descargar PDF**, Guardar/Activar regla.
- **C) Proceso interno:** 3.1 Léxico (tabla de tokens, ER, AFND, AFD, tabla de transiciones, simulador de cadena) · 3.2 Sintáctico (G=(V,T,P,S), derivación, árbol sintáctico gráfico) · 3.3 Semántico (tabla de símbolos, árbol semántico con ↑/↓, diagnósticos) · Traducción.
- Además: **Reglas** (CRUD), **Simulación**, **Dashboard**, **Reportes**.

## 13. Reporte PDF (ReportLab)

Portada (proyecto, fecha, usuario) → código fuente → tabla de tokens → gramática y derivación → árbol sintáctico (PNG/SVG) → tabla de símbolos y árbol semántico → diagnósticos → traducción T-SQL/Python → métricas de tiempo.

---

## 14. Pruebas y métricas (alimentan *Resultados* del TF)

- **Corpus:** 30 válidas + 30 inválidas (10 LEX, 10 SIN, 10 SEM). Cada inválida empieza con `# ESPERA: <CODIGO>`. Ejemplos mínimos (Anexo A del TF): V01–V04, L01–L02, S01–S03, E01–E05.
- **pytest** (unit, golden, corpus parametrizado, cobertura ≥ 80 %), **pytest-benchmark** (RNF1: compilar ≤ 10 ms p95; evaluar ≤ 1 ms por transacción), **Postman/Newman** (API + corpus), **Selenium** (flujo A→B→C), **SonarQube** (0 bugs, 0 vulnerabilidades, cobertura ≥ 80 %, duplicación < 3 %).
- **Equivalencia:** para 10 000 transacciones sintéticas (semilla 42), `evaluator` ≡ Python generado ≡ vista T-SQL (marcada `sqlserver`).
- **Línea base (VD):** las 30 reglas inválidas reescritas a mano en T-SQL → contar cuántas fallan o deciden mal en ejecución vs 0 con CENTINELA.
- `scripts/metricas.py` → `reports/metricas.json` con: categorías reconocidas, % válidas aceptadas, % inválidas rechazadas por fase, p50/p95 por fase, falsos positivos/negativos, equivalencia, decisiones de la simulación, cobertura.

## 15. Matriz de trazabilidad (Anexo B del TF)

| OE | Requerimientos | Código | Pruebas |
|---|---|---|---|
| OE1 | RF2 | grammar/AntifraudeLexer.g4; frontend/lexer.py; infrastructure/visualization/automatas.py; domain/automata.py | tests/unit/test_lexer.py; test_automata.py; corpus léxico |
| OE2 | RF3, RF4 | grammar/AntifraudeParser.g4; frontend/parser.py; frontend/ast_builder.py; visualization/derivacion.py | test_parser.py; test_ast_builder.py; golden derivación |
| OE3 | RNF1, RNF3 | scripts/generar_parser; frontend/generated/ | tests/perf/test_rendimiento.py |
| OE4 | RF5, RF6, RNF4, RNF5 | semantic/* | test_semantic.py; corpus semántico |
| OE5 | RF1, RF7–RF13, RNF2, RNF6, RNF7 | backend/; runtime/; pipeline/; api/; web/ | integration/; postman/; e2e/; SonarQube |

## 16. Cumplimiento de los "5 Tips" del docente

| Tip | Dónde se cumple |
|---|---|
| ¿Se necesita compilador? Sí: hay reglas, condiciones, expresiones, automatización y un mini lenguaje | TF §2 "Nombre y naturaleza de la solución" |
| Pasos: crear lenguaje → validación → traduce (SQL/LP/script) → reporte PDF | Pipeline (Fig. 16) + `/reportes` |
| Máquinas/procesos → Compilador → Sistema empresarial (SQL Server, Dashboard, CRUD, Reportería) | Fig. 13 + módulos api/db/web |
| El operario no escribe: botones generan la instrucción | Constructor visual (RF8) |
| Plataforma: A) Caso, B) Resultado, C) Proceso interno (léxico: tokens/ER/AFND/AFD/tabla; sintáctico: G=(V,T,P,S) y árbol gráfico; semántico: árbol semántico con atributos sintetizados/heredados) + PDF | §12, Fig. 19 |
| DSL y diferencia compilador vs transpilador | TF §2 (CENTINELA es transpilador) |
| Vacío de conocimiento, nombre del proyecto, ubicación en el proceso | Planteamiento + Ishikawa + Fig. 13 |
| AFND/AFD de: solo números, minúsculas, mayúsculas, a–z/A–Z | Figuras 5–8 + §3.3 |
| Tipos de expresiones (aritméticas, relacionales, números) | GLC v2 §4.1 |

## 17. Stack y versiones

Python 3.12 · antlr4-python3-runtime 4.13.2 (+ antlr4-tools / Java 17 para generar) · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · pyodbc + ODBC Driver 18 · Typer · Graphviz (binario del sistema + paquete `graphviz`) · ReportLab + svglib · pytest, pytest-cov, pytest-benchmark, hypothesis (opcional) · ruff, mypy (strict en `domain`/`semantic`), import-linter · Node 20 + React 18 + TypeScript + Vite + Tailwind CSS + shadcn/ui + Monaco + Recharts (detalle en DISENO_UI.md) · Selenium 4 · Postman/Newman · SonarQube Community (Docker).

Convenciones: type hints en todo; dataclasses inmutables en `domain`; sin lógica en routers (solo llaman servicios); mensajes al usuario en español; nombres del dominio en español tal como en este documento; un commit por paso del plan (`paso NN: ...`).
