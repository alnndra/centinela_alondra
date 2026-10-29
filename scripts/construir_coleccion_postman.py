"""Genera tests/postman/centinela.postman_collection.json (Postman v2.1).

La colección se escribe desde Python para no editar a mano un JSON con scripts embebidos.
Uso: python scripts/construir_coleccion_postman.py
"""

import json
import re
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "tests" / "postman" / "centinela.postman_collection.json"
DESTINO_CORPUS = RAIZ / "tests" / "postman" / "centinela_corpus.postman_collection.json"
DATOS_CORPUS = RAIZ / "tests" / "postman" / "corpus.json"
CORPUS = RAIZ / "tests" / "corpus"
FASE_DE_CARPETA = {"lexicas": "LEXICO", "sintacticas": "SINTACTICO", "semanticas": "SEMANTICO"}

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR"
)
E02 = "SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR"

Json = dict[str, Any]


def _script(lineas: list[str], tipo: str = "test") -> Json:
    return {"listen": tipo, "script": {"type": "text/javascript", "exec": lineas}}


def pedido(
    nombre: str,
    metodo: str,
    ruta: str,
    *,
    cuerpo: object = None,
    pruebas: list[str] | None = None,
    previo: list[str] | None = None,
    formdata: list[Json] | None = None,
    consulta: dict[str, str] | None = None,
) -> Json:
    url: Json = {
        "raw": "{{baseUrl}}" + ruta,
        "host": ["{{baseUrl}}"],
        "path": [p for p in ruta.split("/") if p],
    }
    if consulta:
        url["query"] = [{"key": k, "value": v} for k, v in consulta.items()]
        url["raw"] += "?" + "&".join(f"{k}={v}" for k, v in consulta.items())
    solicitud: Json = {"method": metodo, "header": [], "url": url}
    if cuerpo is not None:
        texto = cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo, ensure_ascii=False)
        solicitud["header"] = [{"key": "Content-Type", "value": "application/json"}]
        solicitud["body"] = {"mode": "raw", "raw": texto, "options": {"raw": {"language": "json"}}}
    if formdata is not None:
        solicitud["body"] = {"mode": "formdata", "formdata": formdata}
    eventos = []
    if previo:
        eventos.append(_script(previo, "prerequest"))
    if pruebas:
        eventos.append(_script(pruebas))
    return {"name": nombre, "event": eventos, "request": solicitud}


def estado(codigo: int) -> str:
    return f"pm.test('HTTP {codigo}', () => pm.response.to.have.status({codigo}));"


def prueba(nombre: str, expresion: str) -> str:
    return f"pm.test('{nombre}', () => {expresion});"


def error_uniforme(codigo: str) -> list[str]:
    return [
        "pm.test('Error uniforme', () => {",
        "  const e = pm.response.json().error;",
        "  pm.expect(e).to.have.all.keys('codigo', 'mensaje', 'detalles');",
        f"  pm.expect(e.codigo).to.eql('{codigo}');",
        "});",
    ]


def diagnostico(codigo: str) -> list[str]:
    return [
        estado(200),
        "const d = pm.response.json();",
        prueba("Rechazada", "pm.expect(d.exitosa).to.be.false"),
        prueba(
            f"Diagnóstico {codigo}",
            f"pm.expect(d.diagnosticos.map(x => x.codigo)).to.eql(['{codigo}'])",
        ),
    ]


def regla_json(codigo: str) -> str:
    return '{"nombre": "{{nombreRegla}}", "codigo_fuente": ' + json.dumps(codigo) + "}"


SISTEMA = [
    pedido(
        "Salud",
        "GET",
        "/salud",
        pruebas=[estado(200), prueba("ok", "pm.expect(pm.response.json().estado).to.eql('ok')")],
    ),
]

COMPILACION = [
    pedido(
        "Compilar regla de referencia",
        "POST",
        "/compilar",
        cuerpo={"codigo": REFERENCIA},
        pruebas=[
            estado(200),
            "const d = pm.response.json();",
            prueba("Compila sin errores", "pm.expect(d.exitosa).to.be.true"),
            prueba("21 tokens", "pm.expect(d.tokens.length).to.eql(21)"),
            prueba(
                "T-SQL con la vista",
                "pm.expect(d.traducciones.sql).to.include('dsl.v_decision_antifraude')",
            ),
            prueba(
                "Python",
                "pm.expect(d.traducciones.python).to.include('def evaluar(tx: dict) -> str:')",
            ),
            prueba("Derivación", "pm.expect(d.derivacion[0]).to.eql('PROGRAMA ⇒ REGLA')"),
            prueba("Compila en menos de 10 ms", "pm.expect(d.tiempos_ms.total).to.be.below(10)"),
            "pm.collectionVariables.set('compilacionId', d.compilacion_id);",
        ],
    ),
    pedido(
        "E02 → SEM002", "POST", "/compilar", cuerpo={"codigo": E02}, pruebas=diagnostico("SEM002")
    ),
    pedido(
        "Validación en vivo (sin objetivos)",
        "POST",
        "/compilar",
        cuerpo={"codigo": E02, "objetivos": []},
        pruebas=[
            *diagnostico("SEM002"),
            prueba("No se registra", "pm.expect(d.compilacion_id).to.be.null"),
            prueba("Sin traducción", "pm.expect(d.traducciones).to.eql({})"),
        ],
    ),
    pedido(
        "L01 → LEX001",
        "POST",
        "/compilar",
        cuerpo={"codigo": "SI MONTO_TX > 50$0 ENTONCES BLOQUEAR"},
        pruebas=diagnostico("LEX001"),
    ),
    pedido(
        "S02 → SIN002",
        "POST",
        "/compilar",
        cuerpo={"codigo": "SI MONTO_TX > 5000 ENTONCES"},
        pruebas=diagnostico("SIN002"),
    ),
    pedido(
        "Objetivo inválido → 422",
        "POST",
        "/compilar",
        cuerpo={"codigo": E02, "objetivos": ["cobol"]},
        pruebas=[estado(422), *error_uniforme("SOLICITUD_INVALIDA")],
    ),
    pedido(
        "Compilar archivo .cnl",
        "POST",
        "/compilar/archivo",
        formdata=[{"key": "archivo", "type": "file", "src": "ejemplos/referencia.cnl"}],
        pruebas=[
            estado(200),
            prueba("Compila", "pm.expect(pm.response.json().exitosa).to.be.true"),
        ],
    ),
    pedido(
        "Cuerpo mayor a 1 MB → 413",
        "POST",
        "/compilar",
        cuerpo='{"codigo": "#{{grande}}"}',
        previo=["pm.collectionVariables.set('grande', 'x'.repeat(1100000));"],
        pruebas=[
            estado(413),
            *error_uniforme("DEMASIADO_GRANDE"),
            "pm.collectionVariables.unset('grande');",
        ],
    ),
]

PROCESO = [
    pedido(
        "Gramática",
        "GET",
        "/gramatica",
        pruebas=[
            estado(200),
            prueba("24 terminales", "pm.expect(pm.response.json().T.length).to.eql(24)"),
        ],
    ),
    pedido(
        "Autómatas",
        "GET",
        "/automatas",
        pruebas=[
            estado(200),
            prueba("8 autómatas", "pm.expect(pm.response.json().length).to.eql(8)"),
        ],
    ),
    pedido(
        "Autómata identificador (JSON)",
        "GET",
        "/automatas/identificador",
        pruebas=[
            estado(200),
            prueba(
                "AFD q0, q1, qe",
                "pm.expect(pm.response.json().afd.estados).to.eql(['q0', 'q1', 'qe'])",
            ),
        ],
    ),
    pedido(
        "Autómata número (SVG)",
        "GET",
        "/automatas/numero",
        consulta={"formato": "svg"},
        pruebas=[
            estado(200),
            prueba(
                "Es SVG",
                "pm.expect(pm.response.headers.get('Content-Type')).to.include('image/svg+xml')",
            ),
        ],
    ),
    pedido(
        "Simular MONTO_TX",
        "POST",
        "/automatas/identificador/simular",
        cuerpo={"cadena": "MONTO_TX"},
        pruebas=[
            estado(200),
            prueba("Aceptada", "pm.expect(pm.response.json().aceptada).to.be.true"),
        ],
    ),
    pedido(
        "Reporte PDF",
        "GET",
        "/reportes/compilacion/{{compilacionId}}.pdf",
        pruebas=[
            estado(200),
            prueba(
                "Es PDF",
                "pm.expect(pm.response.headers.get('Content-Type')).to.eql('application/pdf')",
            ),
            prueba("Firma %PDF", "pm.expect(pm.response.text().startsWith('%PDF')).to.be.true"),
        ],
    ),
    pedido(
        "Árbol semántico (SVG)",
        "GET",
        "/arboles/{{compilacionId}}/semantico.svg",
        pruebas=[estado(200), prueba("Es SVG", "pm.expect(pm.response.text()).to.include('<svg')")],
    ),
]

REGLAS = [
    pedido(
        "Crear regla",
        "POST",
        "/reglas",
        cuerpo=regla_json(REFERENCIA),
        previo=["pm.collectionVariables.set('nombreRegla', 'Postman ' + Date.now());"],
        pruebas=[
            estado(201),
            "const r = pm.response.json();",
            prueba("COMPILADA", "pm.expect(r.estado).to.eql('COMPILADA')"),
            "pm.collectionVariables.set('reglaId', r.id);",
        ],
    ),
    pedido(
        "Obtener regla",
        "GET",
        "/reglas/{{reglaId}}",
        pruebas=[
            estado(200),
            prueba(
                "Nombre",
                "pm.expect(pm.response.json().nombre).to.eql(pm.collectionVariables.get('nombreRegla'))",
            ),
        ],
    ),
    pedido(
        "Nombre duplicado → 409",
        "POST",
        "/reglas",
        cuerpo=regla_json("SI MONTO_TX > 1 ENTONCES BLOQUEAR"),
        pruebas=[estado(409), *error_uniforme("REGLA_DUPLICADA")],
    ),
    pedido(
        "Activar regla",
        "POST",
        "/reglas/{{reglaId}}/activar",
        pruebas=[
            estado(200),
            prueba("ACTIVA", "pm.expect(pm.response.json().estado).to.eql('ACTIVA')"),
        ],
    ),
    pedido(
        "Editar con error",
        "PUT",
        "/reglas/{{reglaId}}",
        cuerpo={"codigo_fuente": E02},
        pruebas=[
            estado(200),
            "const r = pm.response.json();",
            prueba("Versión 2", "pm.expect(r.version).to.eql(2)"),
            prueba("BORRADOR", "pm.expect(r.estado).to.eql('BORRADOR')"),
        ],
    ),
    pedido(
        "Activar regla con error → 409",
        "POST",
        "/reglas/{{reglaId}}/activar",
        pruebas=[estado(409), *error_uniforme("REGLA_NO_ACTIVABLE")],
    ),
    pedido(
        "Corregir la regla",
        "PUT",
        "/reglas/{{reglaId}}",
        cuerpo={"codigo_fuente": REFERENCIA},
        pruebas=[
            estado(200),
            prueba("COMPILADA", "pm.expect(pm.response.json().estado).to.eql('COMPILADA')"),
        ],
    ),
    pedido("Activar regla corregida", "POST", "/reglas/{{reglaId}}/activar", pruebas=[estado(200)]),
    pedido(
        "Listar activas",
        "GET",
        "/reglas",
        consulta={"estado": "ACTIVA"},
        pruebas=[
            estado(200),
            prueba(
                "Incluye la regla",
                "pm.expect(pm.response.json().map(r => r.id))"
                ".to.include(Number(pm.collectionVariables.get('reglaId')))",
            ),
        ],
    ),
    pedido(
        "Historial de compilaciones de la regla",
        "GET",
        "/compilaciones",
        consulta={"regla_id": "{{reglaId}}", "limite": "10"},
        pruebas=[
            estado(200),
            prueba(
                "Solo de la regla",
                "pm.expect(pm.response.json().map(c => c.regla_id))"
                ".to.satisfy(ids => ids.every("
                "i => i === Number(pm.collectionVariables.get('reglaId'))))",
            ),
            prueba(
                "Incluye la edición con error",
                "pm.expect(pm.response.json().some(c => !c.exitosa)).to.be.true",
            ),
        ],
    ),
    pedido(
        "Regla inexistente → 404",
        "GET",
        "/reglas/999999999",
        pruebas=[estado(404), *error_uniforme("REGLA_NO_ENCONTRADA")],
    ),
]

SIMULACION = [
    pedido(
        "Simular 2 000 transacciones",
        "POST",
        "/simulaciones",
        cuerpo={"n_transacciones": 2000, "semilla": 42},
        pruebas=[
            estado(200),
            "const s = pm.response.json();",
            prueba(
                "Suma 2 000",
                "pm.expect(s.decisiones.BLOQUEAR + s.decisiones.REVISAR"
                " + s.decisiones.PERMITIR).to.eql(2000)",
            ),
            prueba("Bloquea algo", "pm.expect(s.decisiones.BLOQUEAR).to.be.above(0)"),
            prueba("p95 por transacción < 1 ms", "pm.expect(s.latencia_ms.p95).to.be.below(1)"),
            prueba("Muestra de 20 con la regla aplicada", "pm.expect(s.muestra.length).to.eql(20)"),
            "pm.collectionVariables.set('simulacionId', s.simulacion_id);",
        ],
    ),
    pedido(
        "Dashboard",
        "GET",
        "/dashboard/metricas",
        pruebas=[
            estado(200),
            "const m = pm.response.json();",
            prueba(
                "Última simulación",
                "pm.expect(m.simulacion_id).to.eql(pm.collectionVariables.get('simulacionId'))",
            ),
            prueba(
                "Hay compilaciones con error", "pm.expect(m.compilaciones.con_error).to.be.above(0)"
            ),
        ],
    ),
    pedido(
        "Desactivar regla (borrado lógico)",
        "DELETE",
        "/reglas/{{reglaId}}",
        pruebas=[
            estado(200),
            prueba("INACTIVA", "pm.expect(pm.response.json().estado).to.eql('INACTIVA')"),
        ],
    ),
]

COLECCION: Json = {
    "info": {
        "name": "CENTINELA API",
        "description": "Pruebas de la API REST de CENTINELA (§10). "
        "Generada por scripts/construir_coleccion_postman.py; no editar a mano.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [
        {"name": "Sistema", "item": SISTEMA},
        {"name": "Compilación", "item": COMPILACION},
        {"name": "Proceso interno", "item": PROCESO},
        {"name": "Reglas", "item": REGLAS},
        {"name": "Simulación y dashboard", "item": SIMULACION},
    ],
    "variable": [
        {"key": k, "value": v}
        for k, v in {
            "baseUrl": "http://127.0.0.1:8000/api/v1",
            "compilacionId": "", "reglaId": "", "nombreRegla": "", "simulacionId": "",
        }.items()
    ],
}  # fmt: skip


def datos_corpus() -> list[Json]:
    """Una iteración de Newman por regla del corpus (§14): 30 válidas y 30 inválidas."""
    filas: list[Json] = []
    for archivo in sorted((CORPUS / "validas").glob("*.cnl")):
        codigo = archivo.read_text(encoding="utf-8")
        filas.append({"id": archivo.stem, "codigo": codigo, "esperado": "VALIDA", "fase": ""})
    for archivo in sorted((CORPUS / "invalidas").glob("*/*.cnl")):
        codigo = archivo.read_text(encoding="utf-8")
        esperado = re.match(r"# ESPERA: (\w+)", codigo)
        assert esperado, f"{archivo.name} no declara # ESPERA"
        fase = FASE_DE_CARPETA[archivo.parent.name]
        filas.append(
            {"id": archivo.stem, "codigo": codigo, "esperado": esperado.group(1), "fase": fase}
        )
    return filas


CASO_DEL_CORPUS = pedido(
    "Compilar un caso del corpus",
    "POST",
    "/compilar",
    cuerpo='{"codigo": ""}',
    # el código va como dato de la iteración: JSON.stringify respeta comillas y saltos de línea
    previo=["pm.request.body.raw = JSON.stringify({ codigo: pm.iterationData.get('codigo') });"],
    pruebas=[
        estado(200),
        "const d = pm.response.json();",
        "const id = pm.iterationData.get('id');",
        "const esperado = pm.iterationData.get('esperado');",
        "if (esperado === 'VALIDA') {",
        "  pm.test(id + ': compila sin diagnósticos', () => {",
        "    pm.expect(d.exitosa).to.be.true;",
        "    pm.expect(d.diagnosticos).to.eql([]);",
        "  });",
        "  pm.test(id + ': traduce a T-SQL, Python y JSON', () =>",
        "    pm.expect(Object.keys(d.traducciones).sort()).to.eql(['json', 'python', 'sql']));",
        "} else {",
        "  pm.test(id + ': se rechaza con ' + esperado, () => {",
        "    pm.expect(d.exitosa).to.be.false;",
        "    pm.expect(d.diagnosticos[0].codigo).to.eql(esperado);",
        "  });",
        "  pm.test(id + ': solo errores de su fase', () => pm.expect(",
        "    d.diagnosticos.every(x => x.fase === pm.iterationData.get('fase'))).to.be.true);",
        "}",
    ],
)

COLECCION_CORPUS: Json = {
    "info": {
        "name": "CENTINELA corpus",
        "description": "Corpus del TF por /compilar: se ejecuta con -d tests/postman/corpus.json "
        "(una iteración por regla). Generada por scripts/construir_coleccion_postman.py.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [CASO_DEL_CORPUS],
    "variable": [{"key": "baseUrl", "value": "http://127.0.0.1:8000/api/v1"}],
}


def _escribir(ruta: Path, contenido: object) -> None:
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    _escribir(DESTINO, COLECCION)
    total = sum(len(carpeta["item"]) for carpeta in COLECCION["item"])
    print(f"{total} solicitudes en {DESTINO.relative_to(RAIZ)}")
    _escribir(DESTINO_CORPUS, COLECCION_CORPUS)
    datos = datos_corpus()
    _escribir(DATOS_CORPUS, datos)
    print(f"{len(datos)} casos del corpus en {DATOS_CORPUS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
