# CENTINELA — Compilador de reglas antifraude

Transpilador de un DSL en español (`.cnl`) para reglas antifraude de pasarelas de pago peruanas.
Valida cada regla en tres fases (**léxica, sintáctica y semántica**, con ANTLR 4 y una tabla de símbolos) y,
si es correcta, la traduce a **T-SQL (SQL Server)**, **Python** y **JSON**.

> Trabajo Final de Compiladores — USIL 2026-02 · Trinidad Gamarra, Sebastian Alejandro

```
REGLA 'Monto atipico extranjero' PRIORIDAD 1:
SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR
```

## Estado

En construcción. El avance paso a paso está en [PROGRESO.md](PROGRESO.md).

## Requisitos

Python 3.12 · Java 17+ (solo para regenerar el parser) · Node 20+ · Docker Desktop · Graphviz ·
ODBC Driver 18 for SQL Server.

## Puesta en marcha (Windows / PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env   # completa MSSQL_SA_PASSWORD
```

## Calidad

```powershell
.\.venv\Scripts\python.exe -m pytest           # pruebas
.\.venv\Scripts\ruff.exe check .               # estilo
.\.venv\Scripts\mypy.exe                       # tipos (strict en domain y semantic)
.\.venv\Scripts\lint-imports.exe               # contratos de capas
```

## Documentación

- [docs/CONTEXTO_PROYECTO.md](docs/CONTEXTO_PROYECTO.md): especificación (tokens, gramática, AST, errores, traducción, API y BD).
- [docs/PLAN_EJECUCION.md](docs/PLAN_EJECUCION.md): plan de construcción.
- [docs/DISENO_UI.md](docs/DISENO_UI.md): diseño de la interfaz.
