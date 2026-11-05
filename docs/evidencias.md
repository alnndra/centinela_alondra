# Evidencias — cómo se reproduce cada resultado del TF

Todos los comandos se ejecutan desde la raíz del repositorio con el entorno de Python creado
(ver el [README](../README.md)). Antes de empezar:

- **SQL Server:** levántalo con `docker compose up -d sqlserver`. Las pruebas marcadas `sqlserver`
  y la línea base usan la base `centinela_pruebas`, que se crea sola.
- **API y web:** solo hacen falta para Newman y Selenium.

```powershell
.\.venv\Scripts\python.exe scripts\metricas.py      # todo lo de abajo → reports\metricas.json
```

`scripts/metricas.py` mide al ejecutarse y no copia valores:

- compila el corpus;
- regenera el parser con ANTLR para contar los conflictos y comparar el código generado;
- cronometra 600 compilaciones;
- ejecuta el T-SQL y el Python generados sobre 10 000 transacciones;
- corre la línea base.

Con `--sin-sqlserver` se omiten la equivalencia T-SQL y la línea base.

## 1. Indicadores por objetivo

| Objetivo | Indicador | Meta | Resultado | Campo en `metricas.json` | Prueba que lo respalda |
|---|---|---|---|---|---|
| OE1 | Categorías léxicas con expresión regular | 100 % (24) | 24/24 | `oe1.categorias_lexicas` | `tests/unit/test_lexer.py` |
| OE1 | Autómatas modelados (ER → AFND → AFD) | 8 | 8 | `oe1.automatas_modelados` | `tests/unit/test_automata.py` |
| OE1 | Reglas válidas con todos sus tokens correctos | 100 % | 30/30 | `oe1.tokens_correctos_en_validas` | `tests/unit/test_corpus.py` |
| OE1 | Errores léxicos detectados con su código | 100 % | 10/10 | `oe1.errores_lex_detectados` | corpus `invalidas/lexicas` |
| OE2 | Reglas válidas derivadas sin error | 100 % | 30/30 | `oe2.validas_derivadas_sin_error` | `tests/unit/test_parser.py` |
| OE2 | Conflictos o avisos de ANTLR (`-Werror`) | 0 | 0 | `oe2.antlr.conflictos_o_avisos` | `scripts/generar_parser.ps1` |
| OE2 | Errores sintácticos detectados con su código | 100 % | 10/10 | `oe2.errores_sin_detectados` | corpus `invalidas/sintacticas` |
| OE3 | Análisis léxico + sintáctico, p95 | < 10 ms | 1,04 ms (p50 0,61) | `oe3.lexico_sintactico_ms` | `tests/perf/test_rendimiento.py` |
| OE3 | Compilación completa, p95 (RNF1) | ≤ 10 ms | 1,55 ms (p50 0,94) | `oe3.compilacion_ms` | `tests/perf/test_rendimiento.py` |
| OE3 | Parser versionado idéntico al generado desde `.g4` (RNF3) | 100 % | 3/3 archivos | `oe3.codigo_generado_desde_g4` | `scripts/generar_parser.ps1` |
| OE4 | Errores semánticos detectados con su código | 100 % | 10/10 | `oe4.errores_sem_detectados` | `tests/unit/test_semantic.py` |
| OE4 | Falsos positivos en las reglas válidas | 0 | 0 | `oe4.falsos_positivos_en_validas` | `tests/unit/test_corpus.py` |
| OE4 | Falsos negativos semánticos | 0 | 0 | `oe4.falsos_negativos_semanticos` | `tests/unit/test_corpus.py` |
| OE5 | Reglas inválidas rechazadas | 100 % | 30/30 | `oe5.invalidas_rechazadas` | `tests/unit/test_corpus.py`, Newman (corpus) |
| OE5 | Reglas válidas aceptadas | 100 % | 30/30 | `oe5.validas_aceptadas` | `tests/unit/test_corpus.py`, Newman (corpus) |
| OE5 | Decisiones iguales entre la vista T-SQL y el Python generado (10 000 transacciones) | 100 % | 100 % | `oe5.coincidencia_tsql_vs_python` | `tests/integration/test_sqlserver.py` |
| OE5 | Calidad del código (RNF7) | Quality Gate OK | OK · 93 % de cobertura · 0 bugs · 0 vulnerabilidades · 0,3 % de duplicación | `oe5.sonarqube` | `scripts/calidad.py` |
| RNF1 | Evaluación por transacción, p95 | ≤ 1 ms | 8 µs | `simulacion.evaluacion_por_tx_us` | `tests/perf/test_evaluador.py` |

## 2. Línea base (variable dependiente)

Las 30 reglas inválidas del corpus se reescribieron a mano en T-SQL, como lo haría un analista sin
CENTINELA (`tests/baseline/L01…E10.sql`). Cada archivo lleva:

- `-- DEFECTO`: el error de la regla;
- `-- INTENCION`: lo que el analista quería, en el DSL.

`tests/baseline/linea_base.py` despliega cada vista en SQL Server sobre 10 000 transacciones
(semilla 42) y compara sus decisiones con las de la intención.

```powershell
.\.venv\Scripts\python.exe tests\baseline\linea_base.py
```

| Resultado | T-SQL a mano | CENTINELA |
|---|---|---|
| SQL Server rechaza la vista al desplegarla | 20 | — |
| La vista se crea pero falla al consultarla (conversión de tipos, división entre cero) | 4 | — |
| Corre, pero decide distinto de la intención (E03, E05, E09 y S07) | 4 | — |
| El defecto no afecta al T-SQL (S08, E08) | 2 | — |
| **Fallan o deciden mal** | **28/30** | **0/30** (rechaza las 30 antes de generar código) |
| **Defectuosas que llegan a ejecutarse** | **8** | **0** |

Las decisiones distintas de E03, E05, E09 y S07 afectan a 2 488, 392, 1 489 y 238 transacciones.
S07 además devuelve una acción que no existe (`ALERTAR`).

## 3. Pruebas automatizadas

| Herramienta | Comando | Resultado |
|---|---|---|
| pytest (unitarias, golden, corpus e integración con SQLite) | `.\.venv\Scripts\python.exe -m pytest -m "not sqlserver and not e2e and not perf"` | todas en verde |
| pytest con SQL Server | `.\.venv\Scripts\python.exe -m pytest -m sqlserver` | todas en verde |
| pytest de rendimiento | `.\.venv\Scripts\python.exe -m pytest -m perf` | todas en verde |
| Vitest (web) | `cd web; npm run test:cobertura` | todas en verde |
| Newman: API | tarea *Postman: correr colección* | 30 solicitudes / 77 aserciones → `reports/newman_api.html` |
| Newman: corpus | tarea *Postman: correr colección* | 60 iteraciones / 180 aserciones → `reports/newman_corpus.html` |
| Selenium (API y web levantadas) | `.\.venv\Scripts\python.exe -m pytest -m e2e tests/e2e --junitxml=reports/e2e.xml` | 10/10 |
| SonarQube | `docker compose --profile calidad up -d sonarqube`, luego `python scripts/calidad.py` | Quality Gate OK → `reports/sonar.json` |
| Capas | `.\.venv\Scripts\lint-imports.exe` | 2 contratos respetados |

## 4. Checklist del TF

### Objetivos

- [x] **OE1:** ER, AFND y AFD reconocen el 100 % de las categorías léxicas (24 tokens).
- [x] **OE2:** GLC no ambigua (0 conflictos en ANTLR) que deriva el 100 % de las reglas válidas.
- [x] **OE3:** lexer y parser con ANTLR 4 analizan cada regla en < 10 ms (p95).
- [x] **OE4:** el analizador semántico detecta el 100 % de los errores semánticos del corpus, sin
  falsos positivos.
- [x] **OE5:** las pruebas automatizadas rechazan el 100 % de las reglas inválidas, y el T-SQL
  decide igual que el Python.
- [x] **OG:** la línea base muestra 28/30 reglas defectuosas con T-SQL escrito a mano, frente a 0
  con CENTINELA.
- [ ] Comprensibilidad de los diagnósticos: requiere una encuesta a analistas no programadores
  (`comprensibilidad_diagnosticos` queda en `null`).

### "5 Tips" del docente

- [x] Hace falta un compilador: hay reglas, condiciones, expresiones, automatización y un mini lenguaje.
- [x] Pasos: crear el lenguaje → validar → traducir (T-SQL, Python y JSON) → reporte PDF.
- [x] Procesos → compilador → sistema empresarial: SQL Server, dashboard, CRUD de reglas y reportes.
- [x] El operario no escribe: el constructor visual genera la regla con botones (RF8).
- [x] Plataforma con A) Caso, B) Resultado y C) Proceso interno:
  - léxico: tokens, ER, AFND, AFD y tabla δ;
  - sintáctico: G = (V, T, P, S), derivación y árbol;
  - semántico: árbol con atributos ↑/↓.
- [x] AFND/AFD de solo números, minúsculas, mayúsculas y a–z/A–Z: pestaña Léxico y
  `centinela automata`.
- [x] Expresiones aritméticas, relacionales y numéricas en la GLC.
- [x] CENTINELA es un transpilador: DSL → T-SQL, Python y JSON.

### Requerimientos

- [x] RF1 a RF13 y RNF1 a RNF7, según la matriz de trazabilidad (`docs/CONTEXTO_PROYECTO.md` §15).
- [x] RNF6: el SQL se arma solo desde el AST validado (campos de la lista blanca, literales escapados).
  La simulación usa el evaluador del AST, sin `exec` ni `eval`.

### Entregables

- [x] Repositorio con README, código, gramática, corpus, pruebas y métricas.
- [x] `reports/metricas.json`, reportes de Newman y Selenium y `reports/sonar.json` (se regeneran con
  los comandos de arriba; `reports/` no se versiona).
- [ ] Capturas en `docs/capturas/`: CAP-01 a CAP-17 listas; falta CAP-18 (Quality Gate de SonarQube).
