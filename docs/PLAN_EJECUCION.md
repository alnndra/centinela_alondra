# CENTINELA — Plan de ejecución secuencial para Claude Code

Este plan se ejecuta **en orden, de arriba hacia abajo**. Claude Code lo lee completo y avanza paso a paso.

## Reglas del protocolo (Claude Code debe cumplirlas siempre)

1. **Un paso a la vez.** Antes de empezar un paso, anúncialo: `▶ Paso NN — título`.
2. **Al terminar un paso:**
   1. ejecuta sus *criterios de aceptación* (pruebas, lint) y muestra el resultado;
   2. haz un commit: `git commit -m "paso NN: <título>"` y luego `git push` (si el remoto ya existe);
   3. marca el paso como `[x]` en `PROGRESO.md` y anota la fecha y una línea de resumen;
   4. sigue con el siguiente paso **sin pedir permiso**, salvo que el siguiente sea un ⏸ o un ✅.
3. **⏸ PAUSA (intervención del usuario):**
   - detente y muestra un recuadro **"ACCIÓN REQUERIDA"** con instrucciones numeradas, exactas y para Windows;
   - **no continúes** hasta que el usuario escriba `listo`;
   - después verifica tú mismo que la acción se hizo (comando de comprobación). Si no se hizo, explica qué falta y vuelve a esperar.
4. **✅ CHECKPOINT (fin de fase):**
   - muestra un resumen de la fase: qué se construyó, cómo probarlo en 1–3 comandos y qué sigue;
   - pregunta: **"¿Continúo con la Fase X? (sí / cambios)"**;
   - si el usuario pide cambios, hazlos dentro de la misma fase y vuelve a preguntar.
5. **Si un criterio falla:**
   - corrige y reintenta hasta 3 veces;
   - si sigue fallando, detente, explica la causa y propone opciones.
   - Nunca desactives pruebas para "pasar".
6. **Fuente de verdad:** `docs/CONTEXTO_PROYECTO.md` (nombres, gramática, códigos, contratos) y `docs/DISENO_UI.md` (front). Si algo no está definido, pregunta.
7. **Al retomar una sesión nueva:** lee `PROGRESO.md` y continúa desde el primer paso sin marcar.

---

## FASE 0 — Preparación (la hace el usuario ANTES de abrir Claude Code)

Está descrita en `LEEME_PRIMERO.md`. Claude Code solo verifica en el Paso 01.

---

## FASE 1 — Base del proyecto

### Paso 01 — Verificar el entorno
Comprueba las versiones de: `python --version` (3.12.x), `java -version` (≥ 17), `node -v` (≥ 20), `npm -v`, `docker --version`, `docker compose version`, `git --version`, `dot -V` (Graphviz) y `gh --version` (opcional). Además, revisa en Windows que esté instalado el **ODBC Driver 18 for SQL Server** (`Get-OdbcDriver -Name "*SQL Server*"` en PowerShell).
Muestra una tabla con ✔/✘ por herramienta.
**Criterio:** todo ✔. Si algo es ✘ → ⏸ PAUSA indicando cómo instalar solo lo que falta (con `winget install ...`) y vuelve a verificar al recibir `listo`.

### Paso 02 — Git y repositorio
1. Ejecuta `git init -b main`, crea el `.gitignore` (Python, Node, .env, venv, `__pycache__`, `reports/`, `.idea`, `.vscode/*` excepto settings/launch/tasks/extensions) y haz el primer commit con los archivos del kit.
2. **⏸ PAUSA — ACCIÓN REQUERIDA:**
   1. Entra a https://github.com/new.
   2. Nombre: `centinela-dsl-antifraude`. Visibilidad: **Private**. **No** marques README, .gitignore ni licencia.
   3. Copia la URL HTTPS del repositorio y pégala aquí. Luego escribe `listo`.
3. Ejecuta `git remote add origin <URL>` y `git push -u origin main`. Si pide credenciales → ⏸ PAUSA: "ejecuta `gh auth login` (GitHub.com → HTTPS → navegador) o inicia sesión en la ventana que se abrió; escribe `listo`".

**Criterio:** `git ls-remote origin` responde y la rama `main` está en GitHub.

### Paso 03 — Esqueleto y tooling
Crea la estructura de la sección 8 de `docs/CONTEXTO_PROYECTO.md`:
- **Python:** `pyproject.toml` (paquete `centinela`, src layout) con las dependencias de §17 y los extras `[dev]` (pytest, pytest-cov, pytest-benchmark, ruff, mypy, import-linter, selenium).
- **Configuración:**
  - ruff;
  - mypy (strict en `centinela.domain` y `centinela.semantic`);
  - pytest con los markers `sqlserver`, `e2e` y `perf`, y cobertura con umbral de 80 %;
  - contratos de import-linter (capas).
- **Entorno:** crea el venv `.venv` e instala con `pip install -e .[dev]`. Agrega `src/centinela/config.py` (pydantic-settings) y `.env.example`.
- **Docker:** `docker-compose.yml` con los servicios `sqlserver` (mssql 2022), `api` (imagen con graphviz), `web` y `sonarqube` (perfil `calidad`).
- **VS Code:** carpeta `.vscode/` con `settings.json`, `launch.json` (API, CLI y pytest), `tasks.json` (Generar parser, Test, Cobertura, Métricas, Docker up) y `extensions.json`.
- **Documentación:** un `README.md` inicial.

**Criterio:**
- `pytest` corre;
- `ruff check .` y `lint-imports` pasan;
- `docker compose config` es válido.

### ✅ CHECKPOINT FASE 1
Resume, muestra el árbol de carpetas y pregunta si continúa con la Fase 2.

---

## FASE 2 — Núcleo del compilador (sin base de datos ni web)

### Paso 04 — Gramática ANTLR y generación
Usa `grammar/*.g4` **tal cual**. Crea `scripts/generar_parser.ps1` y `scripts/generar_parser.sh`, que llaman a:
`antlr4 -v 4.13.2 -Dlanguage=Python3 -visitor -no-listener -o src/centinela/frontend/generated grammar/AntifraudeLexer.g4 grammar/AntifraudeParser.g4`
(usando `antlr4-tools`) y crean `__init__.py`. Agrega también la tarea en VS Code y la prueba de humo `tests/unit/test_gramatica_humo.py`: las reglas de §9 y V01–V04 parsean; S01–S03 dan error.
**Criterio:** la generación no da advertencias y la prueba de humo pasa.

### Paso 05 — Dominio
Implementa `src/centinela/domain/`:
- `tipos.py`: TipoDato, Accion, Fase, Severidad y los dominios (RangoNumerico, Enumeracion, Abierto).
- `ast.py`: nodos de §4.2 con `pos` y `tipo`, más el Visitor genérico.
- `diagnosticos.py`: Diagnostico y el catálogo de códigos con plantillas de mensaje y sugerencia.
- `catalogo.py`: los 10 campos de §5.1.
- `automata.py`: AFND/AFD con ε, construcción de subconjuntos, tabla δ, `simular()` y las definiciones de §3.3.
- `resultado.py`: TokenInfo, NodoArbol y CompilationResult.

**Criterio:**
- la construcción de subconjuntos de `[0-9]+` da `{q0}→q0` y `{q0,q1}→q1`;
- las tablas δ son iguales a las del TF;
- mypy strict pasa;
- la cobertura de domain es ≥ 90 %.

### Paso 06 — Lexer, parser y errores
Implementa en `frontend/` los archivos `error_listener.py`, `lexer.py` y `parser.py` según §6:
- `ERROR_LEXICO` con `'` → LEX002; cualquier otro → LEX001;
- SIN001, SIN002 y SIN003;
- el mensaje crudo de ANTLR va a `detalle_tecnico`;
- conversión del parse tree a NodoArbol, con los nombres de G en MAYÚSCULAS.

**Criterio:**
- la tabla de tokens de §9.3 es idéntica a la del TF;
- L01→LEX001, L02→LEX002, S01→SIN001, S02→SIN002 y S03→SIN003, con línea y columna correctas.

### Paso 07 — Constructor del AST
Implementa `frontend/ast_builder.py` (Visitor ANTLR → AST del dominio):
- encadenamiento a la izquierda;
- las agrupaciones no generan nodo;
- Literal tipado.

**Criterio (pruebas golden):**
- el AST de la regla de referencia tiene la forma de la Fig. 15;
- `A Y B O C` se agrupa como `(A Y B) O C`;
- `1 - 2 - 3` se agrupa como `(1 - 2) - 3`.

### Paso 08 — Análisis semántico
Implementa en `semantic/`:
- `symbol_table.py`;
- `type_checker.py` (atributos ↑ y ↓);
- `checks/` (SEM001–SEM010 como estrategias);
- `analyzer.py`.

**Criterio:**
- E01–E05 y un caso por cada SEM dan el código esperado;
- la regla de referencia sale sin diagnósticos y con los tipos de la Fig. 15;
- 0 falsos positivos en el corpus válido disponible.

### Paso 09 — Traductores
Implementa en `backend/`: `base.py`, `orden.py`, `sql_server.py`, `python_gen.py` y `json_gen.py` (§7).
**Criterio:**
- la salida SQL y Python es idéntica carácter por carácter a §9.1 (golden);
- un literal con comilla se escapa bien.

### Paso 10 — Runtime y equivalencia
Implementa `runtime/evaluator.py` (prohibido `eval`/`exec` fuera de las pruebas) y `scripts/seed_transacciones.py` (con semilla).
**Criterio:**
- con 10 000 transacciones (semilla 42), el evaluador ≡ el Python generado en el 100 % de los casos;
- el benchmark marca ≤ 1 ms por transacción.

### Paso 11 — Orquestador y CLI
Implementa `pipeline/compiler.py` (Compilador → CompilationResult, con tiempos por fase; si hay errores LEX/SIN no ejecuta el semántico) y `cli/main.py` (Typer), con estos comandos:
- `centinela compilar <archivo.cnl> [--objetivo sql|python|json] [--tokens] [--json]`
- `centinela automata <id> [--simular CADENA]`

Crea también `ejemplos/referencia.cnl` (regla de §9.1), `ejemplos/v1.cnl` (regla de §9.3) y `ejemplos/error_semantico.cnl` (E02).
**Criterio:** las pruebas de integración con los ejemplos pasan, y la salida es 1 si hay errores.

### Paso 12 — Visualización
Implementa en `infrastructure/visualization/`:
- `automatas.py`: DOT/SVG con AFND y AFD lado a lado, y la tabla δ;
- `gramatica.py`;
- `derivacion.py`: derivación BNF más a la izquierda (§4.3);
- `arboles.py`: árbol sintáctico y semántico con ↑/↓, en los colores del TF.

**Criterio:**
- la derivación de `SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR` es idéntica a §9.2;
- los SVG se generan sin errores.

### ✅ CHECKPOINT FASE 2
Demuestra con `centinela compilar ejemplos/referencia.cnl --tokens` y `centinela automata identificador --simular MONTO_TX`. Muestra la cobertura y pregunta si continúa con la Fase 3.

---

## FASE 3 — Base de datos, API y reporte PDF

### Paso 13 — Levantar SQL Server
1. Copia `.env.example` a `.env` **sin contraseña** y luego haz la pausa.
2. **⏸ PAUSA — ACCIÓN REQUERIDA:**
   1. Abre **Docker Desktop** y espera a que diga *Engine running*.
   2. Abre `.env` y escribe en `MSSQL_SA_PASSWORD` una contraseña fuerte (mínimo 8 caracteres, con mayúsculas, minúsculas, número y símbolo). **No la pegues en el chat.**
   3. Guarda el archivo y escribe `listo`.
3. Ejecuta `docker compose up -d sqlserver` y espera el healthcheck.

**Criterio:** la conexión con pyodbc responde `SELECT 1`.

### Paso 14 — Persistencia
Implementa `infrastructure/db/` con:
- modelos SQLAlchemy de las 6 tablas (§11, Fig. 18);
- Alembic, incluido el esquema `dsl`;
- la semilla del catálogo;
- los repositorios detrás de Protocols.

Implementa también los servicios en `pipeline/servicios/`: `reglas.py`, `simulacion.py` y `metricas.py`.
**Criterio:**
- las pruebas unitarias pasan con SQLite;
- las pruebas `@pytest.mark.sqlserver` pasan contra el contenedor, incluida la vista T-SQL ≡ evaluador.

### Paso 15 — API REST
Implementa `api/` con FastAPI según §10:
- schemas Pydantic que reflejan CompilationResult;
- routers delgados;
- errores uniformes;
- límite de 1 MB;
- CORS y ejemplos OpenAPI.

Crea además `tests/postman/centinela.postman_collection.json` y la tarea "Postman: correr colección" (Newman).
**Criterio:**
- `uvicorn` levanta y `http://localhost:8000/docs` muestra todos los endpoints;
- Newman pasa.

### Paso 16 — Reporte PDF
Implementa `infrastructure/reporting/pdf_report.py` (ReportLab + svglib, §13) y el endpoint `/reportes/compilacion/{id}.pdf`.
**Criterio:** el PDF de la regla de referencia tiene más de 1 página y contiene `v_decision_antifraude`.

### ✅ CHECKPOINT FASE 3
Indica cómo abrir `/docs`, cómo compilar desde Swagger y cómo descargar un PDF. Pregunta si continúa con la Fase 4 (Front).

---

## FASE 4 — Front-end (diseño profesional)

### Paso 17 — Sistema de diseño y App Shell
1. Crea `web/` con Vite + React + TS, Tailwind y shadcn/ui, siguiendo `docs/DISENO_UI.md`:
   - tokens claro y oscuro;
   - fuentes Inter y JetBrains Mono;
   - AppShell con Sidebar y PageHeader;
   - todos los componentes de §5 (con datos simulados donde haga falta).
2. Crea la ruta `/estilos` con un catálogo visual de componentes y estados.
3. Genera los tipos desde el OpenAPI de la API (`openapi-typescript`).

**Criterio:** `npm run build`, `npm run lint` y `npm run test` pasan.

### Paso 18 — ⏸ PAUSA — Revisión visual del sistema de diseño
Levanta `npm run dev` y la API.
**ACCIÓN REQUERIDA:**
1. Abre http://localhost:5173/estilos y compáralo con `docs/referencia/prototipo_ui.png`.
2. Prueba el modo oscuro y achica la ventana.
3. Escribe `listo` si te gusta, o describe los cambios (colores, tamaños, etc.).

Aplica los cambios pedidos y repite la pausa hasta recibir `listo`.

### Paso 19 — Pantalla "Compilar regla"
Implementa la pantalla igual al prototipo:
- stepper de fases;
- A) editor Monaco con el lenguaje `centinela` (tokens de la gramática, autocompletado del catálogo y marcadores de diagnóstico), constructor visual, dropzone y la explicación plegable;
- B) pestañas T-SQL/Python/JSON, KPIs y acciones (PDF, Copiar, Guardar, Activar);
- C) resumen del proceso interno;
- `Ctrl+Enter` para compilar y validación en vivo con 400 ms de debounce.

**Criterio:**
- las pruebas Vitest de los componentes clave pasan;
- con L01, S02 y E02 se ven los diagnósticos y el resaltado en el editor.

### Paso 20 — Proceso interno y Lenguaje
Implementa `/proceso/:id` y `/lenguaje` según `DISENO_UI.md` §6:
- Léxico: tabla de tokens + AutomataPanel con los 8 autómatas, la tabla δ y el simulador animado;
- Sintáctico: G, la derivación y el árbol;
- Semántico: tabla de símbolos, árbol semántico y diagnósticos;
- Traducción.

**Criterio:** el visor de diagramas permite zoom y descarga, y todos los autómatas de §3.3 se muestran.

### Paso 21 — Reglas, Simulación, Dashboard y Reportes
Implementa las 4 pantallas restantes (§6 del diseño):
- CRUD con activar/desactivar y confirmación;
- simulación con progreso;
- dashboard con KPIs y los 4 gráficos;
- reportes con descarga.

Agrega los `data-testid` de §8.
**Criterio:** el build pasa y no hay errores en la consola del navegador.

### Paso 22 — ⏸ PAUSA — Revisión visual completa
Levanta todo con `docker compose up -d` (o en modo dev).
**ACCIÓN REQUERIDA:**
1. Recorre las 7 pantallas siguiendo la lista de `DISENO_UI.md` §10.
2. Escribe `listo`, o la lista de ajustes que quieras.

Repite la pausa hasta recibir `listo`.

### ✅ CHECKPOINT FASE 4
Resume las pantallas y pregunta si continúa con la Fase 5 (Pruebas).

---

## FASE 5 — Pruebas, calidad y métricas

### Paso 23 — Corpus y pruebas del núcleo
1. Completa `tests/corpus/` con 60 reglas:
   - 30 válidas y variadas;
   - 30 inválidas: 10 LEX, 10 SIN y 10 SEM;
   - cada inválida lleva `# ESPERA: <CÓDIGO>` en la primera línea;
   - incluye V01–V04, L01–L02, S01–S03 y E01–E05.
2. Escribe `tests/unit/test_corpus.py` (parametrizado) y `tests/perf/test_rendimiento.py` (compilar ≤ 10 ms en p95; evaluar ≤ 1 ms).

**Criterio:**
- 60/60 casos dan el resultado esperado;
- la cobertura total es ≥ 80 %.

### Paso 24 — ⏸ PAUSA — SonarQube
Ejecuta `docker compose --profile calidad up -d sonarqube`.
**ACCIÓN REQUERIDA:**
1. Abre http://localhost:9000 y entra con `admin` / `admin`; cambia la contraseña cuando lo pida.
2. Ve a *My Account → Security → Generate Token* (tipo *Global Analysis*) y copia el token.
3. Pégalo en `.env` como `SONAR_TOKEN=` (no en el chat). Escribe `listo`.

Después, crea `sonar-project.properties`, ejecuta pytest con `--cov-report=xml` y luego `sonar-scanner` (con la imagen Docker `sonarsource/sonar-scanner-cli`).
**Criterio:** el Quality Gate sale **Passed** (0 bugs, 0 vulnerabilidades, cobertura ≥ 80 % y duplicación < 3 %). Si no pasa, corrige y repite.

### Paso 25 — Pruebas de API y E2E
1. Completa la colección de Postman (§14) y ejecútala con Newman; guarda el reporte HTML en `reports/`.
2. Escribe `tests/e2e/` con Selenium (Chrome headless):
   - flujo: escribir regla → compilar → ver SQL → pestañas del proceso → PDF;
   - flujo de error semántico.
3. Si Chrome no está instalado → ⏸ PAUSA: `winget install Google.Chrome`.

**Criterio:** Newman y Selenium pasan y sus reportes quedan en `reports/`.

### Paso 26 — Línea base y métricas del TF
1. Crea `tests/baseline/` con las 30 reglas inválidas reescritas a mano en T-SQL y un script que las ejecuta contra SQL Server y cuenta fallas o decisiones incorrectas.
2. Escribe `scripts/metricas.py`, que genera `reports/metricas.json` con todos los indicadores de las tablas de Resultados (OE1–OE5) y de la línea base.

**Criterio:** `reports/metricas.json` existe y tiene todos los campos.

### ✅ CHECKPOINT FASE 5
Muestra una tabla con los valores de `metricas.json` frente a las metas del TF y pregunta si continúa con la Fase 6.

---

## FASE 6 — Cierre y evidencias

### Paso 27 — Documentación y versión
1. Termina el `README.md`: descripción, arquitectura (imagen de `docs/referencia/arquitectura.png`), cómo ejecutar, cómo probar y capturas (se agregan luego).
2. Crea `docs/evidencias.md`: qué comando reproduce cada métrica y el checklist del TF marcado.
3. Crea el tag con `git tag v1.0.0` y súbelo con `git push --tags`.

**Criterio:** el repositorio en GitHub muestra el README correctamente.

### Paso 28 — ⏸ PAUSA — Capturas de pantalla
1. Prepara los datos: compila la regla de referencia, guarda 4 reglas del corpus, ejecuta una simulación de 10 000 transacciones y genera un PDF.
2. Muestra la lista de capturas con **nombre exacto, URL y qué debe verse** en cada una (tabla de `LEEME_PRIMERO.md` §4).

**ACCIÓN REQUERIDA:**
1. Toma las capturas con `Win + Shift + S` y guárdalas en `docs/capturas/` con los nombres indicados.
2. Escribe `listo`.

Después, verifica que existen todos los archivos de la tabla, insértalos en el README y haz commit y push.

### Paso 29 — Entrega al documento del TF
Muestra el mensaje final:
- "Envía a tu proyecto de Claude estos archivos: la carpeta `docs/capturas/` completa (CAP-01 a CAP-18), `reports/metricas.json`, `reports/newman.html` y el enlace del repositorio. Allí se actualizará el Word del TF (Resultados, Discusión, Conclusiones, Resumen y Evidencias)."
- "El despliegue en la nube se define en ese momento."

Marca la FASE 6 como completa en `PROGRESO.md`.
