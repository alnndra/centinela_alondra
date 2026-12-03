# Progreso de construcción — CENTINELA

Claude Code marca cada paso al terminarlo: `[x]`, fecha y una línea de resumen.

## ▶ Estado actual y próximo paso (leer primero)

_Actualizado: 2026-11-23 (tras el paso 31). Al cerrar cada tarea, Claude Code actualiza esta sección._

**Hecho en la Fase 7:** paso 30 (rediseño visual + acceso de demostración de un solo usuario, solo visual;
credenciales en `web/src/app/sesion.ts`) y paso 31 (capturas CAP-01 a CAP-14 con el nuevo diseño, ya en el README).

**En espera (decisión del usuario): Paso 32 — dar más presencia visual dentro del sistema** (después del login,
el efecto actual es muy sutil: el vidrio casi no se nota sobre tarjetas blancas y la malla es débil).
Propuesta ya presentada, sin implementar; solo `web/`, sin tocar API, back ni lógica:
- Fondo con malla más saturada y gotas lentas (liquid morph) + retícula blueprint tenue global.
- Vidrio visible: tarjetas más translúcidas, desenfoque fuerte, borde con brillo y sombra; celdas de tablas, editor y código siguen sólidos (contraste AA).
- Kinetic type corto (menos de 0,5 s) en los títulos de página; KPI con cuenta animada y borde según estado.
- Marcas de cota (blueprint) en las tarjetas A, B, C y en el visor de diagramas; sidebar con acento luminoso.
- Gráficos con degradado; pipeline isométrico como cabecera de «Lenguaje y gramática»; fundido breve entre pantallas.
- Sin partículas dentro del sistema (compiten con Monaco y gastan CPU).
- Verificación: Vitest, lint, build, Selenium 10/10, contraste medido en claro y oscuro, capturas de revisión.
Decisiones que faltan del usuario: (1) intensidad: «intensa pero controlada» (recomendada) o moderada;
(2) tema por defecto: primer ingreso en modo oscuro (recomendado) o mantener el actual;
(3) informe Word: no reemplazar sus figuras hasta cerrar este diseño y hacerlo una sola vez (recomendado).

**Pendiente de entrega:** reemplazar en el informe Word las figuras 20 a 33 con las capturas nuevas (confirmar con el
usuario y que cierre el documento antes). Si el paso 32 se hace, repetir antes las capturas afectadas.

**Entorno**
- Front público: https://centinela-dsl-antifraude.vercel.app (Vercel, Root Directory `web`).
- API pública: https://centinela-dsl-antifraude.onrender.com/api/v1 (Render, Docker, SQLite).
  Si Render recrea el contenedor, la demo se recarga sola al arrancar (`centinela sembrar`).
- Local: SQL Server en Docker, API en el puerto 8000 y web en el 5173. Se levantan a mano y,
  si no se piden, no están arriba. Guía y comprobaciones en `docs/DESPLIEGUE.md`.
- Git: el push requiere un token con permiso de escritura (nunca en el chat ni en el repo).

**Pendientes del TF (no bloquean lo visual)**
- CAP-18: captura del Quality Gate de SonarQube (análisis OK; falta recuperar el acceso a su pantalla).
- Encuesta de comprensibilidad: el `[X] sobre 5` del informe sigue resaltado.
- Informe Word: actualizar el índice (clic derecho → Actualizar campo). Si el front cambia
  mucho, hay que volver a tomar las capturas CAP-01 a CAP-14 y reemplazarlas en el informe y el README.
- Opcional: etiqueta `v1.0.1` con capturas y despliegue.
- Parte C del entorno de demo: monitor externo (UptimeRobot) a `/api/v1/salud` cada 5 minutos.

## Fase 1 — Base
- [x] Paso 01 — Verificar entorno — 2026-10-29: Python 3.12.10, Java 20, Node 24, Docker 29.8, Git 2.42, Graphviz 16.1, gh 2.103, ODBC 18 ✔
- [x] Paso 02 — Git y repositorio ⏸ — 2026-10-29: repo privado https://github.com/straytg/centinela-dsl-antifraude, rama main publicada
- [x] Paso 03 — Esqueleto y tooling — 2026-10-29: pyproject (src layout), ruff, mypy strict domain/semantic, pytest+cobertura 80 %, import-linter (2 contratos), config.py, docker-compose, .vscode, README
- [x] ✅ Checkpoint Fase 1 — 2026-10-29: aprobado; venv recreado tras mover la carpeta fuera de OneDrive

## Fase 2 — Núcleo del compilador
- [x] Paso 04 — Gramática ANTLR y generación — 2026-10-29: scripts generar_parser (.ps1/.sh) con -Werror, parser ANTLR 4.13.2 sin advertencias, humo: §9 y V01–V04 parsean, S01–S03 fallan
- [x] Paso 05 — Dominio — 2026-10-29: tipos, AST + Visitor, diagnósticos (15 códigos), catálogo de 10 campos, 8 autómatas con subconjuntos/tabla δ/simulación, CompilationResult; mypy strict ✔, cobertura domain 99 %
- [x] Paso 06 — Lexer, parser y errores — 2026-10-29: tabla de tokens §9.3 idéntica al TF; L01→LEX001, L02→LEX002, S01→SIN001, S02→SIN002, S03→SIN003 con línea/columna (base 0); ANTLR crudo en detalle_tecnico; árbol con G en MAYÚSCULAS
- [x] Paso 07 — Constructor del AST — 2026-10-29: Visitor ANTLR → AST; golden Fig. 15 ✔, `A Y B O C` = (A Y B) O C ✔, `1 - 2 - 3` = (1 - 2) - 3 ✔, agrupaciones sin nodo, Literal tipado; Regla.pos = posición del SI
- [x] Paso 08 — Análisis semántico — 2026-10-29: tabla de símbolos, verificador de tipos ↑/↓, SEM001–SEM010 como estrategias; E01–E05 ✔, referencia sin diagnósticos con tipos de la Fig. 15, 0 falsos positivos; corpus inicial (V01–V04, L01–L02, S01–S03, E01–E05)
- [x] Paso 09 — Traductores — 2026-10-29: T-SQL, Python y JSON; SQL/Python idénticos carácter por carácter a §9.1 (tests/golden), orden de evaluación, escape de literales (`'`→`''`), lista blanca de campos, paréntesis solo donde lo exige el AST
- [x] Paso 10 — Runtime y equivalencia — 2026-10-29: evaluador por cierres (sin eval/exec, verificado por prueba), generador con semilla 42 (incluye bordes); evaluador ≡ Python generado en 100 % de 10 000 tx × 7 programas; ≈1,7 µs/tx (límite 1 ms); pytest fijado <9 por pytest-benchmark; corregido BOM/mojibake del `__init__` generado (paso 04)
- [x] Paso 11 — Orquestador y CLI — 2026-10-29: `Compilador` → CompilationResult con tiempos por fase (corta ante LEX/SIN), serialización JSON, CLI `compilar` y `automata` (salida 0/1/2), ejemplos/*.cnl; la derivación se inyecta (la implementa infraestructura en el paso 12)
- [x] Paso 12 — Visualización — 2026-10-29: derivación BNF idéntica a §9.2 (golden + prueba de que cada paso aplica una producción de G), G=(V,T,P,S) verificada contra el lexer generado, SVG de autómatas (AFND/AFD lado a lado), árbol sintáctico y semántico con ↑/↓ en los colores del TF; Graphviz se localiza solo si no está en el PATH; CLI usa `crear_compilador()` (con derivación) y tiene `__main__`
- [x] ✅ Checkpoint Fase 2 — 2026-10-29: aprobado (360 pruebas, cobertura 98 %)

## Fase 3 — Base de datos, API y PDF
- [x] Paso 13 — Levantar SQL Server ⏸ — 2026-10-29: .env creado (contraseña solo local), contenedor centinela-sqlserver-1 healthy, pyodbc + ODBC 18 → SELECT 1 = 1 (SQL Server 16.0 Developer)
- [x] Paso 14 — Persistencia — 2026-10-29: 6 tablas (Fig. 18) con Alembic + esquema dsl + semilla del catálogo, repositorios tras Protocols, servicios reglas/simulación/métricas; 38 pruebas SQLite + 6 SQL Server; vista T-SQL ≡ evaluador en 10 000 tx con 7 reglas; `/` en T-SQL como CAST(... AS FLOAT)
- [x] Paso 15 — API REST — 2026-10-29: 13 rutas /api/v1 (compilar, archivo, reglas CRUD + activar, autómatas, gramática, árboles SVG, simulaciones, dashboard, salud), errores uniformes {error:{codigo,mensaje,detalles}}, 413/415/422; Swagger /docs ✔; 29 pruebas de API ✔; Newman 27 solicitudes / 65 aserciones contra SQL Server ✔
- [x] Paso 16 — Reporte PDF — 2026-10-29: infrastructure/reporting (ReportLab + svglib, fuentes TrueType con ↑ ↓ → ⇒), puerto GeneradorReporte + ServicioReportes, GET /api/v1/reportes/compilacion/{id}.pdf; referencia → 6 páginas con v_decision_antifraude ✔; 9 pruebas nuevas; Newman 28 / 68 ✔
- [x] ✅ Checkpoint Fase 3 — 2026-10-29: aprobado (437 pruebas + 6 SQL Server, Newman 28 / 68, PDF verificado por el usuario desde Swagger)

## Fase 4 — Front-end
- [x] Paso 17 — Sistema de diseño y App Shell — 2026-10-29: web/ con Vite + React 18 + TS, Tailwind (tokens claro/oscuro de §3), primitivos shadcn/ui (Radix), Inter + JetBrains Mono locales; AppShell (sidebar 220 px → íconos < 1024 px), PageHeader; los 19 componentes de §5 (Monaco con lenguaje `centinela` empaquetado sin CDN, marcadores, autocompletado del catálogo); ruta /estilos con datos reales del compilador; tipos con openapi-typescript; build + lint (0 avisos) + 30 pruebas Vitest ✔; sin scroll horizontal a 1024 y 768 px
- [x] Paso 18 — Revisión visual del sistema de diseño ⏸ — 2026-10-29: aprobado por el usuario (más detalles visuales en la revisión del paso 22)
- [x] Paso 19 — Pantalla Compilar regla — 2026-10-29: stepper, A) Monaco + constructor + dropzone + explicación plegable, B) T-SQL/Python/JSON + KPIs + PDF/Copiar/Guardar/Activar, C) resumen 3.1–3.3 + Traducción; Ctrl+Enter (una sola compilación) y validación en vivo a 400 ms con `objetivos: []` (solo análisis, no se registra); L01/S02/E02 subrayan el editor y listan LEX001/SIN002/SEM002 (verificado en Chrome contra SQL Server); 36 pruebas Vitest; móvil con pestañas A/B/C; Newman 29 / 73
- [x] Paso 20 — Proceso interno y Lenguaje — 2026-10-29: /proceso/:id (léxico: tokens + galería de los 8 autómatas de §3.3 con ER/AFND/AFD/δ/simulador; sintáctico: G, derivación y árbol; semántico: símbolos, diagnósticos y árbol ↑/↓; traducción: tabla §7.1 + salidas) y /lenguaje (Σ, 24 tokens con ER, precedencias, G, catálogo, V01–V04 abren en el editor); visor con zoom y descarga SVG/PNG verificado en Chrome; 40 pruebas Vitest
- [x] Paso 21 — Reglas, Simulación, Dashboard, Reportes — 2026-10-29: CRUD con filtro por estado, activar/desactivar con confirmación y detalle con historial + PDF; simulación con progreso, KPIs, matriz de fraude y muestra con la regla aplicada; dashboard con 4 KPIs y 5 gráficas (paleta validada con el script de dataviz, tabla alternativa en cada una, trama en BLOQUEAR); reportes con vista previa del PDF; API ampliada con aprobación del usuario: GET /compilaciones y `muestra` en /simulaciones (§10 actualizado); data-testid de §8 completos; consola sin errores y sin scroll horizontal a 1024/768 px; 48 pruebas Vitest, 443 + 6 pytest, Newman 30 / 77
- [x] Paso 22 — Revisión visual completa ⏸ — 2026-10-29: aprobado por el usuario; en la revisión se corrigió Ctrl+Enter (candado contra compilaciones dobles, ignora diálogos), el ojo de Reportes y el detalle de Reglas (se llevan a la vista y marcan la fila), la dona del dashboard (fecha de la simulación y aviso si las reglas cambiaron, `simulacion_fecha` en /dashboard/metricas), `centinela --help` en consola Windows y `baseUrl` obsoleto; informe del TF actualizado (docx y md) con índice completo y enlazado
- [x] ✅ Checkpoint Fase 4 — 2026-10-29: aprobado (7 pantallas; 49 Vitest, 444 + 6 pytest, Newman 30 / 77)

## Fase 5 — Pruebas y métricas
- [x] Paso 23 — Corpus y pruebas del núcleo — 2026-10-29: corpus de 60 reglas (30 válidas V01–V30; 10 LEX, 10 SIN y 10 SEM con `# ESPERA`; incluye el Anexo A), verificado caso por caso contra el compilador; tests/unit/test_corpus.py: 60/60 (válidas sin ningún diagnóstico; inválidas rechazadas con el código esperado y sin errores de otra fase); tests/perf/test_rendimiento.py: compilar p95 1,65 ms (≤ 10) y evaluar con 33 reglas p95 7,3 µs (≤ 1 ms); 620 + 6 pruebas; cobertura 98 %
- [x] Paso 24 — SonarQube ⏸ — 2026-10-29: Quality Gate **Passed** (SonarQube 26.10): 0 bugs, 0 vulnerabilidades, 0 code smells, 0 hotspots, cobertura 93 % (Python 98 %, front 91 %), duplicación 0,3 % sobre 11 112 líneas; scripts/calidad.py (coberturas + sonar-scanner en Docker + resultado en reports/sonar.json); se corrigieron 11 bugs reales del front (promesas sin manejar, regex de zona horaria, sort sin comparador) y una prueba; S2245 en transacciones.py queda como excepción revisada (lote sintético con semilla); 19 pruebas Vitest nuevas (editor, visor, router, /estilos, flujos guardar/activar)
- [x] Paso 25 — Pruebas de API y E2E — 2026-10-29: Newman: colección de API 30 solicitudes / 77 aserciones y colección del corpus 60 iteraciones / 180 aserciones (una por regla, datos en tests/postman/corpus.json), reportes HTML en reports/newman_api.html y newman_corpus.html; Selenium (tests/e2e, Chrome headless): flujo regla válida escribir → compilar → T-SQL → tokens y árboles → PDF descargado y verificado, flujo de error semántico (subrayado en vivo, SEM002, Activar deshabilitado), carga de .cnl y constructor visual (RF8) y las 7 pantallas sin errores de consola: 10/10, reporte reports/e2e.xml; Vite deja de vigilar web/coverage
- [x] Paso 26 — Línea base y métricas — 2026-10-29: línea base en tests/baseline (las 30 inválidas escritas a mano en T-SQL con DEFECTO e INTENCION, desplegadas en centinela_pruebas sobre 10 000 tx): 20 error al desplegar, 4 error en ejecución, 4 decisión incorrecta, 2 correctas → 28/30 fallan y 8 llegan a ejecutarse; CENTINELA rechaza 30/30 y 0 llegan a ejecución. scripts/metricas.py → reports/metricas.json: OE1 24/24 categorías, 100 % tokens, LEX 10/10; OE2 30/30 derivadas, 0 conflictos ANTLR (-Werror), SIN 10/10; OE3 léxico+sintáctico p50 0,62 / p95 1,19 ms, código generado 100 % idéntico al .g4; OE4 SEM 10/10, 0 FP / 0 FN; OE5 30/30 rechazadas, 30/30 aceptadas, T-SQL ≡ Python 100 % en 10 000 tx, Quality Gate OK; comprensibilidad pendiente (encuesta)
- [x] ✅ Checkpoint Fase 5 — 2026-10-30: aprobado

## Fase 6 — Cierre
- [x] Paso 27 — Documentación y versión v1.0.0 — 2026-10-30: README final (arquitectura, funciones, puesta en marcha, pruebas, resultados), docs/evidencias.md (comando y campo de metricas.json por indicador, línea base, checklist del TF), comando `centinela migrar` para crear la base y aplicar migraciones; tag v1.0.0
- [ ] Paso 28 — Capturas de pantalla ⏸ — 2026-11-05: CAP-01 a CAP-17 entregadas e insertadas en el README. Antes (2026-10-31): datos preparados (referencia = compilación 174, 5 reglas activas, simulación de 10 000 tx, reports/reporte_referencia.pdf); capturas pospuestas por el usuario; CAP-18 (Quality Gate de SonarQube) pendiente: el análisis dio OK (reports/sonar.json, 5-nov) pero falta recuperar el acceso a la interfaz de Sonar
- [x] Paso 29 — Entrega al documento del TF — 2026-10-31: mensaje de entrega mostrado; falta adjuntar las capturas del paso 28
- [x] Extra — Despliegue en Vercel — 2026-10-31: docs/DESPLIEGUE.md (front en Vercel, API aparte: túnel, contenedor con SQLite o SQL Server); la imagen de la API migra al arrancar y usa `$PORT`; CORS por regex (`API_CORS_ORIGIN_REGEX`); ensayo con front estático + API en otro origen + SQLite vacía: E2E 10/10; imagen Docker construida y probada. Falta publicar en Vercel y en un proveedor de la API (requiere cuentas)
- [x] Extra — Datos de demostración automáticos — 2026-11-22: `centinela sembrar` (reglas de demo + simulación si la base está vacía) en el arranque del contenedor; 622 pruebas; validado con la imagen y una base vacía

## Fase 7 — Ajustes visuales del front (EN CURSO)
Reglas de esta fase:
- Seguir `docs/DISENO_UI.md` y no tocar la lógica ni los nombres de la API.
- Cada paso: pruebas de Vitest y Selenium (10/10) en verde, commit `paso NN: ...`, push y esta bitácora.
- Al terminar, repetir las capturas afectadas (README e informe) y revisar `docs/evidencias.md`.
- [x] Paso 30 — Rediseño visual y acceso de demostración — 2026-11-22: solo `web/` (más el `conftest.py` de Selenium). Fuente de display Space Grotesk; gradient mesh de fondo; glassmorphism en tarjetas, KPI, stepper, popovers y sidebar (tablas, editor y código quedan sólidos); blueprint en Proceso interno y visor de diagramas; liquid morph en el indicador de la sidebar y en la fase en curso; pantalla de acceso con partículas, ASCII art, kinetic type e ilustración isométrica; EmptyState isométrico; `prefers-reduced-motion` respetado. Login de un solo usuario (solo visual, `sessionStorage`; no protege la API) con cierre de sesión. Vitest 75/75, ESLint y `tsc` limpios, build OK, Selenium 10/10 (el `conftest.py` deja la sesión iniciada). Sin cambios en API, back ni lógica del front.
- [x] Paso 31 — Capturas CAP-01 a CAP-14 con el nuevo diseño — 2026-11-22: tomadas con Selenium a 1920 px (mismos nombres y tamaños que las anteriores; API en SQLite con la demo sembrada) y reemplazadas en `docs/capturas/`, por lo que el README ya las muestra.
- [x] Corrección del docente: tokens agrupadores — 2026-12-01 (rama `alondra`): un token es un agrupador y `SI`, `ENTONCES`… son lexemas (PALABRA_RESERVADA, ACCION, OP_LOGICO, OP_RELACIONAL, OP_ARITMETICO, DELIMITADOR, IDENTIFICADOR, NUMERO, CADENA, BOOLEANO; `domain/categorias.py`). La tabla de tokens tiene las columnas de la hoja del docente (Token (agrupador) · Lexemas · Notación regex · Lenguaje · Notación por conjuntos) en Lenguaje y en Proceso interno → Léxico; un autómata AFND → AFD por token y pestaña «Tabla AFND». Sin cambios de diseño. ANTLR conserva sus tipos internos para el parser (G y la derivación no cambian). Falta: actualizar la tabla de tokens y las capturas del informe Word.
- [x] Autómatas con el formato de los ejemplos del docente (láminas 17–23 de «5 Tips proyecto Compiladores») — 2026-12-02 (repo `alnndra/centinela_alondra`, `main`): vista «AFND → AFD» lado a lado; flechas rotuladas con los símbolos (`0-9`, `A-Z, _`, `.`) en lugar del nombre de la clase; estado inicial en verde y «Inicio»; `qe` ya no se dibuja (sigue en la Tabla AFD, salida dorada intacta); ficha de cada autómata con Q, estado inicial, aceptación, Σ, δ como función y «Acepta…» (`DefinicionAutomata.acepta`, `ClaseSimbolo.simbolos`).
- [x] Segunda corrección del docente: autómatas «tal cual la hoja de tips» — 2026-12-03 (repo `alnndra/centinela_alondra` `main` y rama `alondra`): el AFD ya **no se minimiza** (sale del AFND por subconjuntos y la ficha muestra qué conjunto representa cada estado); `solo_numeros`, `solo_minusculas`, `solo_mayusculas` y `letras` copiados de las láminas 17–19 (λ en minúsculas/mayúsculas; único ajuste: el AFD sin el bucle en q0 para que sea determinista, decidido por la usuaria); ficha con tabla Desde | Símbolo | Hacia. Cambia la tabla dorada del AFD de IDENTIFICADOR (ahora q0, q1, q2, qe): **hay que actualizar el documento del TF**.
- [ ] Paso 32 — Más presencia visual dentro del sistema (propuesta aprobada solo en parte: faltan las 3 decisiones de «Estado actual»).
- [ ] Informe Word (`Avance02_TF_Compiladores_TrinidadGamarra.docx`): reemplazar las figuras 20 a 33 por las nuevas capturas (pendiente de confirmación del usuario; el archivo puede estar abierto o con cambios propios). CAP-15 a CAP-17 no cambian.
