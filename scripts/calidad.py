"""Análisis de calidad con SonarQube (RNF7).

Genera la cobertura de Python (pytest) y del front (Vitest), ejecuta sonar-scanner en Docker
dentro de la red de docker compose, espera el resultado y lo compara con la meta del TF:
0 bugs, 0 vulnerabilidades, cobertura >= 80 % y duplicación < 3 %.

Requisitos: `docker compose --profile calidad up -d sonarqube` y SONAR_TOKEN en .env.
Uso: python scripts/calidad.py [--sin-pruebas]
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from base64 import b64encode
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SONAR_LOCAL = "http://localhost:9000"
SONAR_EN_RED = "http://sonarqube:9000"  # nombre del servicio dentro de la red de compose
RED = "centinela_default"
ESCANER = "sonarsource/sonar-scanner-cli"
CLAVE = "centinela"
METRICAS = (
    "bugs,vulnerabilities,code_smells,security_hotspots,coverage,duplicated_lines_density,ncloc"
)
META = {
    "bugs": ("== 0", lambda v: v == 0),
    "vulnerabilities": ("== 0", lambda v: v == 0),
    "coverage": (">= 80 %", lambda v: v >= 80),
    "duplicated_lines_density": ("< 3 %", lambda v: v < 3),
}


def token() -> str:
    """Lee SONAR_TOKEN de .env sin imprimirlo nunca."""
    valor = os.environ.get("SONAR_TOKEN", "")
    if not valor:
        texto = (RAIZ / ".env").read_text(encoding="utf-8")
        m = re.search(r"^SONAR_TOKEN=(.*)$", texto, re.M)
        valor = m.group(1).strip() if m else ""
    if not valor or valor.startswith("<"):
        sys.exit("Falta SONAR_TOKEN en .env (My Account → Security → Generate Tokens).")
    return valor


def ejecutar(comando: list[str], cwd: Path = RAIZ, **kw) -> None:
    print("›", " ".join(comando[:6]), "…" if len(comando) > 6 else "")
    subprocess.run(comando, cwd=cwd, check=True, **kw)


def coberturas() -> None:
    python = RAIZ / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    # sin las de rendimiento: la instrumentación de cobertura las vuelve varias veces más lentas
    # y mediría al instrumentador; RNF1 se comprueba aparte con `pytest -m perf`
    ejecutar(
        [
            str(python),
            "-m",
            "pytest",
            "-q",
            "-m",
            "not sqlserver and not e2e and not perf",
            "--cov=centinela",
            "--cov-report=xml:reports/coverage.xml",
        ]
    )
    npm = "npm.cmd" if os.name == "nt" else "npm"
    ejecutar([npm, "run", "test:cobertura"], cwd=RAIZ / "web")


def lcov_relativo() -> None:
    """Vitest escribe rutas absolutas (C:\\…\\web\\src\\x.ts); el escáner corre en Linux."""
    lcov = RAIZ / "web" / "coverage" / "lcov.info"
    web = (RAIZ / "web").resolve()

    def relativa(m: re.Match[str]) -> str:
        ruta = Path(m.group(1))
        ruta = ruta if ruta.is_absolute() else web / ruta
        return "SF:" + ruta.resolve().relative_to(RAIZ.resolve()).as_posix()

    lcov.write_text(
        re.sub(r"^SF:(.+)$", relativa, lcov.read_text(encoding="utf-8"), flags=re.M),
        encoding="utf-8",
    )


def escanear(clave_token: str) -> str:
    """Ejecuta el escáner y devuelve el id de la tarea que SonarQube procesa después."""
    entorno = {**os.environ, "SONAR_TOKEN": clave_token}
    comando = ["docker", "run", "--rm", "--network", RED]
    comando += ["-e", f"SONAR_HOST_URL={SONAR_EN_RED}", "-e", "SONAR_TOKEN"]
    comando += ["-v", f"{RAIZ.as_posix()}:/usr/src", ESCANER]
    print("›", " ".join(comando[:6]), "…")
    salida = subprocess.run(
        comando, cwd=RAIZ, env=entorno, capture_output=True, text=True, encoding="utf-8"
    )
    print("\n".join(salida.stdout.splitlines()[-6:]))
    if salida.returncode != 0:
        print(salida.stdout[-3000:], salida.stderr[-3000:], sep="\n")
        sys.exit("El escáner de SonarQube falló.")
    m = re.search(r"api/ce/task\?id=([\w-]+)", salida.stdout)
    if not m:
        sys.exit("El escáner no informó el id de la tarea de análisis.")
    return m.group(1)


def api(ruta: str, clave_token: str) -> dict:
    pedido = urllib.request.Request(SONAR_LOCAL + ruta)
    pedido.add_header("Authorization", "Basic " + b64encode(f"{clave_token}:".encode()).decode())
    with urllib.request.urlopen(pedido, timeout=30) as respuesta:
        return json.loads(respuesta.read())


def esperar_analisis(clave_token: str, tarea: str) -> str:
    for _ in range(120):
        t = api(f"/api/ce/task?id={tarea}", clave_token)["task"]
        if t["status"] in ("SUCCESS", "FAILED", "CANCELED"):
            if t["status"] != "SUCCESS":
                sys.exit(f"El análisis terminó en {t['status']}: {t.get('errorMessage', '')}")
            return t["analysisId"]
        time.sleep(2)
    sys.exit("SonarQube no terminó de procesar el análisis a tiempo.")


def resultado(clave_token: str, analisis: str) -> bool:
    puerta = api(f"/api/qualitygates/project_status?analysisId={analisis}", clave_token)[
        "projectStatus"
    ]
    medidas = api(f"/api/measures/component?component={CLAVE}&metricKeys={METRICAS}", clave_token)
    valores = {m["metric"]: float(m["value"]) for m in medidas["component"]["measures"]}
    print(f"\nQuality Gate de SonarQube: {puerta['status']}")
    print(f"{'Métrica':28} {'Valor':>8}  Meta (TF)")
    cumple = True
    for metrica in METRICAS.split(","):
        valor = valores.get(metrica, 0.0)
        meta, regla = META.get(metrica, ("", None))
        ok = regla(valor) if regla else True
        cumple &= ok
        marca = "" if not regla else ("✔" if ok else "✘")
        print(f"{metrica:28} {valor:>8g}  {meta} {marca}")
    (RAIZ / "reports").mkdir(exist_ok=True)
    (RAIZ / "reports" / "sonar.json").write_text(
        json.dumps(
            {"quality_gate": puerta["status"], "medidas": valores, "cumple_meta_tf": cumple},
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\nPanel: {SONAR_LOCAL}/dashboard?id={CLAVE}")
    return cumple and puerta["status"] in ("OK", "NONE")


def main() -> None:
    clave_token = token()
    if "--sin-pruebas" not in sys.argv:
        coberturas()
    lcov_relativo()
    tarea = escanear(clave_token)
    sys.exit(0 if resultado(clave_token, esperar_analisis(clave_token, tarea)) else 1)


if __name__ == "__main__":
    main()
