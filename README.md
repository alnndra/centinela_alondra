# CENTINELA — Compilador de reglas antifraude

Transpilador de un DSL en español (`.cnl`) para las reglas antifraude de las pasarelas de pago
peruanas. Cada regla pasa por tres análisis: **léxico, sintáctico y semántico**, hechos con
ANTLR 4 y una tabla de símbolos. Si no tiene errores, se traduce a **T-SQL (SQL Server)**,
**Python** y **JSON**. Si tiene errores, el analista recibe un diagnóstico en lenguaje de negocio
con su código y su línea, y la regla no llega a producción.

> Trabajo Final de Compiladores — USIL 2026-02 · Trinidad Gamarra, Sebastian Alejandro

```
# Regla de referencia (ejemplos/referencia.cnl)
REGLA 'Monto atipico extranjero' PRIORIDAD 1:
SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR
```

```sql
CREATE OR ALTER VIEW dsl.v_decision_antifraude AS
SELECT t.tx_id,
  CASE
    WHEN (t.monto_tx > t.promedio_30d * 3) AND (t.pais_origen IN (N'VE', N'NG'))
      THEN N'BLOQUEAR'   -- 'Monto atipico extranjero' (prioridad 1)
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
```

## Arquitectura

![Arquitectura de CENTINELA](docs/referencia/arquitectura.png)

| Capa | Carpeta | Qué hace |
|---|---|---|
| Dominio | `src/centinela/domain` | Tipos, AST (Visitor), diagnósticos, catálogo de campos y los 8 autómatas |
| Frontend del compilador | `src/centinela/frontend` | Lexer y parser ANTLR (`grammar/*.g4`), errores LEX/SIN y constructor del AST |
| Semántico | `src/centinela/semantic` | Tabla de símbolos, tipos (atributos ↑/↓) y reglas SEM001–SEM010 |
| Backend del compilador | `src/centinela/backend` | Generadores de T-SQL, Python y JSON |
| Runtime | `src/centinela/runtime` | Evaluador del AST (sin `exec`/`eval`) y transacciones sintéticas |
| Pipeline | `src/centinela/pipeline` | Orquesta las fases y define los puertos (Protocols) |
| Infraestructura | `src/centinela/infrastructure` | SQL Server (SQLAlchemy + Alembic), Graphviz y reporte PDF |
| API | `src/centinela/api` | FastAPI, prefijo `/api/v1` |
| Web | `web/` | React 18 + TypeScript + Vite + Tailwind + Monaco |

El núcleo (dominio, frontend, semántico, backend y runtime) no depende de la infraestructura, de la
API ni de la web. `import-linter` lo comprueba en cada ejecución.

## Funciones

- **Compilar regla:** la regla se escribe en el editor Monaco (con resaltado y validación en vivo),
  se arma con los botones del constructor visual o se sube como archivo `.cnl`. El resultado se ve
  en T-SQL, Python y JSON y se descarga como **reporte PDF**.
- **Proceso interno:**
  - **Léxico:** tokens, expresiones regulares, AFND, AFD, tabla δ y simulador de cadenas.
  - **Sintáctico:** G = (V, T, P, S), derivación más a la izquierda y árbol sintáctico.
  - **Semántico:** tabla de símbolos, árbol con atributos ↑/↓ y diagnósticos.
- **Reglas:** CRUD con estados (borrador, compilada, activa e inactiva) y la activación de las reglas.
- **Simulación:** las reglas activas se evalúan sobre 10 000 transacciones sintéticas (semilla 42).
- **Dashboard:** KPIs, decisiones de la última simulación y la evolución de las compilaciones.
- **Reportes:** historial de compilaciones y la descarga de su PDF.
- **CLI:**
  - `centinela compilar <archivo.cnl>`
  - `centinela automata <id> --simular <cadena>`
  - `centinela migrar`

## Requisitos

Python 3.12 · Node 20+ · Docker Desktop · Graphviz · ODBC Driver 18 for SQL Server ·
Java 17+ (solo para regenerar el parser).

## Puesta en marcha (Windows / PowerShell)

```powershell
# 1. Entorno de Python
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

# 2. Configuración: completa MSSQL_SA_PASSWORD en .env (no se versiona)
Copy-Item .env.example .env

# 3. SQL Server en Docker y la base de datos
docker compose up -d sqlserver
.\.venv\Scripts\centinela.exe migrar

# 4. API (http://127.0.0.1:8000/docs)
.\.venv\Scripts\python.exe -m uvicorn centinela.api.main:app --reload --port 8000

# 5. Web (http://localhost:5173), en otra terminal
cd web
npm install
npm run dev
```

Para levantar todo con contenedores, usa `docker compose up -d --build` (la API crea la base y las
tablas al arrancar) y abre http://localhost:5173.

- Las tareas de VS Code (`Terminal → Run Task`) reúnen estos comandos.
- Sin SQL Server, la API funciona con SQLite: pon `DATABASE_URL=sqlite:///./centinela.db` en `.env`.
- El front se despliega en **Vercel** (root directory `web/`, variable `VITE_API_URL`) y la API va
  aparte; la guía paso a paso y el ensayo que se hizo están en [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

## Pruebas y calidad

| Qué | Comando |
|---|---|
| Unitarias, golden, corpus e integración (SQLite) | `.\.venv\Scripts\python.exe -m pytest -m "not sqlserver and not e2e and not perf"` |
| Integración con SQL Server (vista T-SQL ≡ evaluador) | `.\.venv\Scripts\python.exe -m pytest -m sqlserver` |
| Rendimiento (RNF1) | `.\.venv\Scripts\python.exe -m pytest -m perf` |
| Estilo, tipos y capas | `ruff check .` · `mypy` · `lint-imports` |
| Web (Vitest + ESLint + build) | `cd web; npm test; npm run lint; npm run build` |
| API y corpus con Postman/Newman | Tarea *Postman: correr colección* (reportes en `reports/newman_*.html`) |
| E2E con Selenium (API y web levantadas) | `.\.venv\Scripts\python.exe -m pytest -m e2e tests/e2e` |
| SonarQube | `docker compose --profile calidad up -d sonarqube`, luego `python scripts/calidad.py` |
| Línea base (T-SQL a mano) | `python tests/baseline/linea_base.py` |
| Métricas del TF | `python scripts/metricas.py` → `reports/metricas.json` |

El detalle de cada métrica y el comando que la reproduce están en
[docs/evidencias.md](docs/evidencias.md).

## Resultados

| Objetivo | Meta | Resultado |
|---|---|---|
| OE1: categorías léxicas reconocidas | 100 % (24) | 24/24 · LEX 10/10 |
| OE2: reglas válidas derivadas por la GLC | 100 % | 30/30 · 0 conflictos de ANTLR · SIN 10/10 |
| OE3: análisis léxico + sintáctico (p95) | < 10 ms | 1,04 ms |
| OE4: errores semánticos detectados | 100 % | 10/10 · 0 falsos positivos / negativos |
| OE5: inválidas rechazadas · T-SQL ≡ Python | 100 % | 30/30 · 100 % en 10 000 transacciones |
| Línea base: las 30 inválidas escritas a mano en T-SQL | — | 28 fallan o deciden mal, 8 llegan a ejecutarse (con CENTINELA: 0) |
| SonarQube | Quality Gate OK | OK · 93 % de cobertura · 0 bugs · 0 vulnerabilidades |

## Capturas

**CAP-01 · Compilar la regla de referencia (A: caso, B: resultado, C: proceso interno)**

![Compilar la regla de referencia (A: caso, B: resultado, C: proceso interno)](docs/capturas/CAP-01_compilar_regla_referencia.png)

**CAP-02 · Resultado en T-SQL**

![Resultado en T-SQL](docs/capturas/CAP-02_resultado_tsql.png)

**CAP-03 · Resultado en Python**

![Resultado en Python](docs/capturas/CAP-03_resultado_python_json.png)

**CAP-04 · Regla armada solo con el constructor visual**

![Regla armada solo con el constructor visual](docs/capturas/CAP-04_constructor_visual.png)

**CAP-05 · Fase léxica: tabla de tokens**

![Fase léxica: tabla de tokens](docs/capturas/CAP-05_lexico_tokens.png)

**CAP-06 · Fase léxica: AFND/AFD y tabla δ**

![Fase léxica: AFND/AFD y tabla δ](docs/capturas/CAP-06_lexico_afnd_afd.png)

**CAP-07 · Fase sintáctica: gramática G = (V, T, P, S) y derivación**

![Fase sintáctica: gramática G = (V, T, P, S) y derivación](docs/capturas/CAP-07_sintactico_gramatica_derivacion.png)

**CAP-08 · Fase sintáctica: árbol sintáctico**

![Fase sintáctica: árbol sintáctico](docs/capturas/CAP-08_sintactico_arbol.png)

**CAP-09 · Fase semántica: árbol y tabla de símbolos**

![Fase semántica: árbol y tabla de símbolos](docs/capturas/CAP-09_semantico_arbol_tabla_simbolos.png)

**CAP-10 · Error semántico SEM002 marcado en el editor**

![Error semántico SEM002 marcado en el editor](docs/capturas/CAP-10_error_semantico.png)

**CAP-11 · Lista de reglas con sus estados**

![Lista de reglas con sus estados](docs/capturas/CAP-11_reglas_crud.png)

**CAP-12 · Simulación de 10 000 transacciones**

![Simulación de 10 000 transacciones](docs/capturas/CAP-12_simulacion.png)

**CAP-13 · Dashboard con indicadores y gráficos**

![Dashboard con indicadores y gráficos](docs/capturas/CAP-13_dashboard.png)

**CAP-14 · Primera página del reporte PDF**

![Primera página del reporte PDF](docs/capturas/CAP-14_reporte_pdf.png)

**CAP-15 · Pruebas unitarias e integración con cobertura (pytest)**

![Pruebas unitarias e integración con cobertura (pytest)](docs/capturas/CAP-15_pytest_cobertura.png)

**CAP-16 · Pruebas de la API con Newman**

![Pruebas de la API con Newman](docs/capturas/CAP-16_newman_postman.png)

**CAP-17 · Pruebas de extremo a extremo con Selenium**

![Pruebas de extremo a extremo con Selenium](docs/capturas/CAP-17_selenium_e2e.png)

_Falta CAP-18 (Quality Gate de SonarQube); su resultado está en `reports/sonar.json`._

## Documentación

- [docs/CONTEXTO_PROYECTO.md](docs/CONTEXTO_PROYECTO.md): especificación (tokens, gramática, AST, errores, traducción, API y BD).
- [docs/DISENO_UI.md](docs/DISENO_UI.md): diseño de la interfaz.
- [docs/evidencias.md](docs/evidencias.md): cómo se reproduce cada métrica y el checklist del TF.
- [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md): front en Vercel y API en otro servicio.
- [docs/PLAN_EJECUCION.md](docs/PLAN_EJECUCION.md) y [PROGRESO.md](PROGRESO.md): plan de construcción y avance.
