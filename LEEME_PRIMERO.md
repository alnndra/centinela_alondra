# LÉEME PRIMERO — Cómo arrancar CENTINELA con Claude Code

**Nombre del proyecto:** CENTINELA — Compilador de reglas antifraude
**Repositorio GitHub:** `centinela-dsl-antifraude` (privado desde el inicio; se hace público al final solo si el curso lo exige)
**Paquete Python:** `centinela` · **Extensión del DSL:** `.cnl`

---

## 1. Fase 0 — Lo que haces tú una sola vez (≈ 30–45 min)

1. **Instala las herramientas** (PowerShell como administrador):
   ```powershell
   winget install Python.Python.3.12
   winget install EclipseAdoptium.Temurin.17.JDK
   winget install OpenJS.NodeJS.LTS
   winget install Docker.DockerDesktop
   winget install Git.Git
   winget install GitHub.cli
   winget install Graphviz.Graphviz
   winget install Microsoft.VisualStudioCode
   winget install Google.Chrome
   ```
   - Además, instala el **ODBC Driver 18 for SQL Server** desde la página de Microsoft ("Download ODBC Driver for SQL Server").
   - Reinicia la PC al terminar, porque Docker y el PATH lo necesitan.
2. **Crea una cuenta en GitHub** si no tienes una (https://github.com/signup).
3. **Descomprime** `centinela-kit.zip` en una ruta corta, por ejemplo `C:\proyectos\centinela-dsl-antifraude`. Tiene que quedar así:
   ```
   centinela-dsl-antifraude\
     CLAUDE.md  LEEME_PRIMERO.md  PROGRESO.md
     docs\  (CONTEXTO_PROYECTO.md, PLAN_EJECUCION.md, DISENO_UI.md, referencia\)
     grammar\  (AntifraudeLexer.g4, AntifraudeParser.g4)
   ```
4. **Abre esa carpeta en VS Code** (*Archivo → Abrir carpeta*) e instala la extensión **Claude Code**. Si prefieres la terminal, ejecuta `claude` dentro de la carpeta.

> El Word del TF **no** va en esta carpeta: guárdalo aparte. Lo actualizamos en tu proyecto de Claude con las capturas y métricas.

## 2. Prompt maestro (pégalo en Claude Code al empezar)

```
Lee CLAUDE.md, docs/CONTEXTO_PROYECTO.md, docs/PLAN_EJECUCION.md, docs/DISENO_UI.md y PROGRESO.md.
Ejecuta docs/PLAN_EJECUCION.md en orden siguiendo su protocolo:
- avanza paso a paso, con pruebas, commit y PROGRESO.md al cerrar cada paso;
- en cada ⏸ PAUSA detente, muéstrame "ACCIÓN REQUERIDA" y espera a que escriba "listo";
- en cada ✅ CHECKPOINT resume la fase y pídeme confirmación para continuar.
Antes de empezar, resume en 10 líneas la arquitectura y el contrato CompilationResult y
dime cuál es el primer paso pendiente.
```

**Si cierras VS Code o se corta la sesión**, abre Claude Code otra vez y pega esto:
```
Lee CLAUDE.md y PROGRESO.md y continúa el plan desde el primer paso sin marcar.
```

## 3. Cuándo te va a pedir algo (pausas ⏸)

| Paso | Qué harás tú |
|---|---|
| 01 | Instalar solo lo que falte, si algo no está |
| 02 | Crear el repo `centinela-dsl-antifraude` en GitHub y pegar su URL; `gh auth login` si te lo pide |
| 13 | Abrir Docker Desktop y escribir la contraseña de SQL Server en `.env` |
| 18 | Revisar el sistema de diseño en `localhost:5173/estilos` |
| 22 | Revisar las 7 pantallas del front |
| 24 | Entrar a SonarQube, crear el token y pegarlo en `.env` |
| 25 | Instalar Chrome, si no lo tienes |
| 28 | Tomar las capturas de pantalla |

Además, al final de cada una de las 6 fases te pedirá confirmación (✅) antes de seguir.

## 4. Nomenclatura de capturas (Paso 28)

Guárdalas en `docs/capturas/` en **PNG**, con la ventana del navegador maximizada (1920×1080 si puedes) y sin datos personales visibles.

| Archivo | Pantalla / qué debe verse | Va en el TF |
|---|---|---|
| `CAP-01_compilar_regla_referencia.png` | `/` con la regla de referencia compilada; A, B y C visibles | Evidencias (1) |
| `CAP-02_resultado_tsql.png` | Pestaña T-SQL del resultado | Evidencias (2) |
| `CAP-03_resultado_python_json.png` | Pestaña Python (o JSON) | Evidencias |
| `CAP-04_constructor_visual.png` | Regla armada solo con los botones del constructor | Evidencias / RF8 |
| `CAP-05_lexico_tokens.png` | Proceso interno → Léxico: tabla de tokens | Evidencias (3) |
| `CAP-06_lexico_afnd_afd.png` | AFND/AFD de un token y su tabla δ | Evidencias (3) |
| `CAP-07_sintactico_gramatica_derivacion.png` | G = (V, T, P, S) y derivación | Evidencias (3) |
| `CAP-08_sintactico_arbol.png` | Árbol sintáctico | Evidencias (3) |
| `CAP-09_semantico_arbol_tabla_simbolos.png` | Árbol semántico y tabla de símbolos | Evidencias (3) |
| `CAP-10_error_semantico.png` | Regla E02 con su diagnóstico SEM002 marcado en el editor | Evidencias (4) |
| `CAP-11_reglas_crud.png` | Lista de reglas con estados | Evidencias / RF12 |
| `CAP-12_simulacion.png` | Resultado de la simulación de 10 000 transacciones | Evidencias / RF13 |
| `CAP-13_dashboard.png` | Dashboard con KPIs y gráficos | Evidencias (6) |
| `CAP-14_reporte_pdf.png` | Primera página del PDF generado | Evidencias (5) |
| `CAP-15_pytest_cobertura.png` | Terminal con pytest y la cobertura total | Pruebas / OE5 |
| `CAP-16_newman_postman.png` | Reporte de Newman (todas las pruebas en verde) | Pruebas |
| `CAP-17_selenium_e2e.png` | Terminal con las pruebas E2E aprobadas | Pruebas |
| `CAP-18_sonarqube_quality_gate.png` | Quality Gate **Passed** con cobertura y duplicación | Pruebas / RNF7 |

## 5. Qué me devuelves al final (en el proyecto de Claude)

- La carpeta `docs/capturas/` completa, de CAP-01 a CAP-18.
- `reports/metricas.json` y `reports/newman.html`.
- El enlace del repositorio de GitHub.

Con eso completo en el Word del TF:
- los valores en amarillo de Resultados, Discusión, Conclusiones y Resumen;
- las capturas en Evidencias;
- el índice.

Después definimos el despliegue en la nube y el almacenamiento del entregable.
