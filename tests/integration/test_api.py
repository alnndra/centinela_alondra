"""API REST (§10) con TestClient sobre SQLite: contratos, errores uniformes y límites."""

from collections.abc import Iterator
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from centinela.api import deps
from centinela.api.main import crear_app
from centinela.infrastructure.db.migraciones import aplicar_migraciones
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import crear_motor, fabrica_sesiones

RAIZ = Path(__file__).resolve().parents[2]
REFERENCIA = (RAIZ / "ejemplos" / "referencia.cnl").read_text(encoding="utf-8")
E02 = "SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR"
API = "/api/v1"


@pytest.fixture
def cliente(tmp_path: Path) -> Iterator[TestClient]:
    url = f"sqlite:///{(tmp_path / 'api.db').as_posix()}"
    aplicar_migraciones(url)
    motor = crear_motor(url)
    fabrica = fabrica_sesiones(motor)

    def uow_de_prueba() -> Iterator[UnidadDeTrabajoSql]:
        with fabrica() as sesion:
            yield UnidadDeTrabajoSql(sesion)

    app = crear_app()
    app.dependency_overrides[deps.obtener_uow] = uow_de_prueba
    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente
    motor.dispose()


def _error(respuesta) -> dict:  # type: ignore[no-untyped-def,type-arg]
    cuerpo = respuesta.json()
    assert set(cuerpo) == {"error"}
    assert set(cuerpo["error"]) == {"codigo", "mensaje", "detalles"}
    return cuerpo["error"]


# ---------------------------------------------------------------- sistema y documentación
def test_salud_y_documentacion(cliente: TestClient) -> None:
    assert cliente.get(f"{API}/salud").json()["estado"] == "ok"
    assert cliente.get("/docs").status_code == 200
    rutas = set(cliente.get("/openapi.json").json()["paths"])
    assert {
        f"{API}/compilar", f"{API}/compilar/archivo", f"{API}/reglas", f"{API}/reglas/{{regla_id}}",
        f"{API}/reglas/{{regla_id}}/activar", f"{API}/automatas",
        f"{API}/automatas/{{automata_id}}", f"{API}/automatas/{{automata_id}}/simular",
        f"{API}/gramatica", f"{API}/simulaciones",
        f"{API}/dashboard/metricas", f"{API}/arboles/{{compilacion_id}}/{{tipo}}.svg",
        f"{API}/reportes/compilacion/{{compilacion_id}}.pdf", f"{API}/compilaciones",
    } <= rutas  # fmt: skip


def test_cors_permite_el_front(cliente: TestClient) -> None:
    r = cliente.options(
        f"{API}/compilar",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"


# ---------------------------------------------------------------- compilar
def test_compilar_la_regla_de_referencia(cliente: TestClient) -> None:
    r = cliente.post(f"{API}/compilar", json={"codigo": REFERENCIA})
    assert r.status_code == 200
    datos = r.json()
    assert datos["exitosa"] is True
    assert datos["compilacion_id"] >= 1
    assert len(datos["tokens"]) == 21
    assert datos["derivacion"][0] == "PROGRAMA ⇒ REGLA"
    assert datos["arbol_sintactico"]["nombre"] == "PROGRAMA"
    assert datos["ast"]["reglas"][0]["prioridad"] == 1
    assert len(datos["tabla_simbolos"]) == 10
    assert "dsl.v_decision_antifraude" in datos["traducciones"]["sql"]
    assert set(datos["tiempos_ms"]) >= {"lexico", "sintactico", "semantico", "total"}


def test_compilar_solo_algunos_objetivos(cliente: TestClient) -> None:
    r = cliente.post(f"{API}/compilar", json={"codigo": REFERENCIA, "objetivos": ["python"]})
    assert set(r.json()["traducciones"]) == {"python"}


def test_una_regla_con_errores_responde_200_con_diagnosticos(cliente: TestClient) -> None:
    datos = cliente.post(f"{API}/compilar", json={"codigo": E02}).json()
    assert datos["exitosa"] is False
    assert datos["traducciones"] == {}
    d = datos["diagnosticos"][0]
    assert (d["codigo"], d["fase"], d["linea"], d["columna"]) == ("SEM002", "SEMANTICO", 1, 3)


@pytest.mark.parametrize(
    ("codigo", "esperado"),
    [
        ("SI MONTO_TX > 50$0 ENTONCES BLOQUEAR", "LEX001"),
        ("SI PAIS_ORIGEN == 'PE ENTONCES PERMITIR", "LEX002"),
        ("MONTO_TX > 5000 ENTONCES BLOQUEAR", "SIN001"),
        ("SI MONTO_TX > 5000 ENTONCES", "SIN002"),
        ("SI (MONTO_TX > 5000 ENTONCES BLOQUEAR", "SIN003"),
    ],
)
def test_diagnosticos_lexicos_y_sintacticos(
    cliente: TestClient, codigo: str, esperado: str
) -> None:
    datos = cliente.post(f"{API}/compilar", json={"codigo": codigo}).json()
    assert [d["codigo"] for d in datos["diagnosticos"]] == [esperado]
    assert datos["ast"] is None


def test_validacion_en_vivo_sin_objetivos_no_se_registra(cliente: TestClient) -> None:
    antes = cliente.get(f"{API}/dashboard/metricas").json()["compilaciones"]
    datos = cliente.post(f"{API}/compilar", json={"codigo": E02, "objetivos": []}).json()
    assert datos["compilacion_id"] is None
    assert datos["traducciones"] == {}
    assert [d["codigo"] for d in datos["diagnosticos"]] == ["SEM002"]
    assert cliente.get(f"{API}/dashboard/metricas").json()["compilaciones"] == antes


def test_objetivo_invalido_da_error_uniforme_422(cliente: TestClient) -> None:
    r = cliente.post(f"{API}/compilar", json={"codigo": REFERENCIA, "objetivos": ["cobol"]})
    assert r.status_code == 422
    error = _error(r)
    assert error["codigo"] == "SOLICITUD_INVALIDA"
    assert error["detalles"][0]["campo"].startswith("objetivos")


def test_cuerpo_mayor_a_1_mb_es_413(cliente: TestClient) -> None:
    # Entre 1 MB y 1 MB + holgura multipart: un JSON no tiene holgura.
    r = cliente.post(f"{API}/compilar", json={"codigo": "#" + "x" * 1_060_000})
    assert r.status_code == 413
    assert _error(r)["codigo"] == "DEMASIADO_GRANDE"


# ---------------------------------------------------------------- compilar archivo
def test_compilar_archivo_cnl(cliente: TestClient) -> None:
    archivo = ("referencia.cnl", REFERENCIA.encode("utf-8"), "text/plain")
    datos = cliente.post(f"{API}/compilar/archivo", files={"archivo": archivo}).json()
    assert datos["exitosa"] is True
    assert "a partir de referencia.cnl" in datos["traducciones"]["sql"]


def test_archivo_con_otra_extension_es_415(cliente: TestClient) -> None:
    r = cliente.post(f"{API}/compilar/archivo", files={"archivo": ("x.txt", b"SI", "text/plain")})
    assert r.status_code == 415
    assert _error(r)["codigo"] == "TIPO_NO_SOPORTADO"


def test_archivo_mayor_a_1_mb_es_413(cliente: TestClient) -> None:
    grande = b"#" + b"x" * (1_048_576 + 10)
    r = cliente.post(f"{API}/compilar/archivo", files={"archivo": ("g.cnl", grande, "text/plain")})
    assert r.status_code == 413


def test_archivo_que_no_es_utf8_es_422(cliente: TestClient) -> None:
    latin = "SI X == 'ñ'".encode("latin-1")
    r = cliente.post(f"{API}/compilar/archivo", files={"archivo": ("l.cnl", latin, "text/plain")})
    assert r.status_code == 422
    assert "UTF-8" in _error(r)["mensaje"]


# ---------------------------------------------------------------- reglas
def test_flujo_completo_de_una_regla(cliente: TestClient) -> None:
    r = cliente.post(f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA})
    assert r.status_code == 201
    regla = r.json()
    assert (regla["estado"], regla["accion"], regla["version"]) == ("COMPILADA", "BLOQUEAR", 1)
    rid = regla["id"]

    assert cliente.get(f"{API}/reglas/{rid}").json()["nombre"] == "Ref"
    assert cliente.post(f"{API}/reglas/{rid}/activar").json()["estado"] == "ACTIVA"
    assert [r["id"] for r in cliente.get(f"{API}/reglas", params={"estado": "ACTIVA"}).json()] == [
        rid
    ]

    editada = cliente.put(f"{API}/reglas/{rid}", json={"codigo_fuente": E02}).json()
    assert (editada["version"], editada["estado"]) == (2, "BORRADOR")
    r = cliente.post(f"{API}/reglas/{rid}/activar")
    assert r.status_code == 409
    assert _error(r)["codigo"] == "REGLA_NO_ACTIVABLE"

    assert cliente.delete(f"{API}/reglas/{rid}").json()["estado"] == "INACTIVA"
    assert len(cliente.get(f"{API}/reglas").json()) == 1  # el borrado es lógico


def test_nombre_duplicado_es_409(cliente: TestClient) -> None:
    cliente.post(f"{API}/reglas", json={"nombre": "R", "codigo_fuente": REFERENCIA})
    r = cliente.post(f"{API}/reglas", json={"nombre": "R", "codigo_fuente": REFERENCIA})
    assert r.status_code == 409
    assert _error(r)["codigo"] == "REGLA_DUPLICADA"


def test_regla_inexistente_es_404(cliente: TestClient) -> None:
    r = cliente.get(f"{API}/reglas/999")
    assert r.status_code == 404
    assert _error(r)["codigo"] == "REGLA_NO_ENCONTRADA"


def test_estado_invalido_es_422(cliente: TestClient) -> None:
    assert cliente.get(f"{API}/reglas", params={"estado": "OTRO"}).status_code == 422


# ---------------------------------------------------------------- autómatas y gramática
def test_automatas(cliente: TestClient) -> None:
    lista = cliente.get(f"{API}/automatas").json()
    assert len(lista) == 14
    assert lista[0] == {
        "id": "palabra_reservada", "nombre": "PALABRA_RESERVADA",
        "er": "REGLA|PRIORIDAD|SI|ENTONCES|EN", "tiene_afnd": True, "token": "PALABRA_RESERVADA",
    }  # fmt: skip
    assert [a["token"] for a in lista if a["token"]] == [
        "PALABRA_RESERVADA", "ACCION", "OP_LOGICO", "OP_RELACIONAL", "OP_ARITMETICO",
        "DELIMITADOR", "IDENTIFICADOR", "NUMERO", "CADENA", "BOOLEANO",
    ]  # fmt: skip
    datos = cliente.get(f"{API}/automatas/identificador").json()
    assert datos["afd"]["estados"] == ["q0", "q1", "q2", "qe"]
    assert datos["token"] == "IDENTIFICADOR"
    assert datos["tabla_afnd"]["columnas"][-1]["nombre"] == "ε"
    svg = cliente.get(f"{API}/automatas/numero", params={"formato": "svg"})
    assert svg.headers["content-type"].startswith("image/svg+xml")
    assert "<svg" in svg.text
    assert cliente.get(f"{API}/automatas/nada").status_code == 404


def test_simular_cadena(cliente: TestClient) -> None:
    datos = cliente.post(
        f"{API}/automatas/identificador/simular", json={"cadena": "MONTO_TX"}
    ).json()
    assert datos["aceptada"] is True
    assert len(datos["pasos"]) == 8
    assert datos["estados"][-1] == "q2"
    rechazo = cliente.post(f"{API}/automatas/numero/simular", json={"cadena": "250."}).json()
    assert rechazo["aceptada"] is False


def test_gramatica(cliente: TestClient) -> None:
    datos = cliente.get(f"{API}/gramatica").json()
    assert datos["S"] == "PROGRAMA"
    assert len(datos["T"]) == 24
    assert datos["texto"].startswith("G = (V, T, P, S)")


# ---------------------------------------------------------------- árboles
def test_arboles_svg_de_una_compilacion(cliente: TestClient) -> None:
    cid = cliente.post(f"{API}/compilar", json={"codigo": REFERENCIA}).json()["compilacion_id"]
    for tipo in ("sintactico", "semantico"):
        r = cliente.get(f"{API}/arboles/{cid}/{tipo}.svg")
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("image/svg+xml")


def test_arbol_de_una_compilacion_con_error_sintactico_es_409(cliente: TestClient) -> None:
    cid = cliente.post(f"{API}/compilar", json={"codigo": "SI MONTO_TX >"}).json()["compilacion_id"]
    assert cliente.get(f"{API}/arboles/{cid}/sintactico.svg").status_code == 409
    assert cliente.get(f"{API}/arboles/{cid}/semantico.svg").status_code == 409
    assert cliente.get(f"{API}/arboles/999/semantico.svg").status_code == 404


# ---------------------------------------------------------------- simulación y dashboard
def test_simulacion_y_dashboard(cliente: TestClient) -> None:
    rid = cliente.post(f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA}).json()[
        "id"
    ]
    cliente.post(f"{API}/reglas/{rid}/activar")
    resumen = cliente.post(f"{API}/simulaciones", json={"n_transacciones": 1000}).json()
    assert resumen["n_transacciones"] == 1000
    assert sum(resumen["decisiones"].values()) == 1000
    assert resumen["reglas_activas"] == 1

    m = cliente.get(f"{API}/dashboard/metricas").json()
    assert m["simulacion_id"] == resumen["simulacion_id"]
    assert m["decisiones"] == resumen["decisiones"]
    assert m["compilaciones"]["total"] >= 1


def test_dashboard_es_una_foto_de_la_ultima_simulacion(cliente: TestClient) -> None:
    """Escenario reportado: se simula con una regla activa, luego se desactiva."""
    regla = cliente.post(
        f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA}
    ).json()
    cliente.post(f"{API}/reglas/{regla['id']}/activar")
    cliente.post(f"{API}/simulaciones", json={"n_transacciones": 2000})
    con_regla = cliente.get(f"{API}/dashboard/metricas").json()
    assert con_regla["decisiones"]["BLOQUEAR"] > 0

    desactivada = cliente.delete(f"{API}/reglas/{regla['id']}").json()
    despues = cliente.get(f"{API}/dashboard/metricas").json()
    assert despues["decisiones"] == con_regla["decisiones"]  # la foto no cambia sola
    assert despues["simulacion_fecha"] is not None
    assert despues["simulacion_fecha"] <= desactivada["actualizado_en"]  # el front avisa que cambió

    cliente.post(f"{API}/simulaciones", json={"n_transacciones": 2000})
    nueva = cliente.get(f"{API}/dashboard/metricas").json()
    assert nueva["decisiones"] == {"BLOQUEAR": 0, "REVISAR": 0, "PERMITIR": 2000}


@pytest.mark.parametrize("n", [0, 100_001])
def test_simulacion_fuera_de_rango_es_422(cliente: TestClient, n: int) -> None:
    r = cliente.post(f"{API}/simulaciones", json={"n_transacciones": n})
    assert r.status_code == 422


def test_ruta_inexistente_tiene_error_uniforme(cliente: TestClient) -> None:
    r = cliente.get(f"{API}/nada")
    assert r.status_code == 404
    assert _error(r)["codigo"] == "NO_ENCONTRADO"


# ---------------------------------------------------------------- reporte PDF
def test_reporte_pdf_de_una_compilacion(cliente: TestClient) -> None:
    rid = cliente.post(f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA}).json()
    cid = cliente.post(f"{API}/compilar", json={"codigo": REFERENCIA}).json()["compilacion_id"]
    r = cliente.get(f"{API}/reportes/compilacion/{cid}.pdf")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert f'filename="centinela_compilacion_{cid}.pdf"' in r.headers["content-disposition"]
    lector = PdfReader(BytesIO(r.content))
    assert len(lector.pages) > 1
    assert "v_decision_antifraude" in "".join(p.extract_text() for p in lector.pages)
    assert rid["estado"] == "COMPILADA"


def test_reporte_de_compilacion_inexistente_es_404(cliente: TestClient) -> None:
    r = cliente.get(f"{API}/reportes/compilacion/999999.pdf")
    assert r.status_code == 404
    assert _error(r)["codigo"] == "COMPILACION_NO_ENCONTRADA"


# ---------------------------------------------------------------- historial de compilaciones
def test_compilaciones_recientes_primero_y_por_regla(cliente: TestClient) -> None:
    rid = cliente.post(f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA}).json()[
        "id"
    ]
    cliente.put(f"{API}/reglas/{rid}", json={"codigo_fuente": E02})
    suelta = cliente.post(f"{API}/compilar", json={"codigo": E02}).json()["compilacion_id"]
    cliente.post(f"{API}/compilar", json={"codigo": E02, "objetivos": []})  # no se registra

    todas = cliente.get(f"{API}/compilaciones").json()
    assert [c["id"] for c in todas] == sorted((c["id"] for c in todas), reverse=True)
    assert todas[0]["id"] == suelta
    assert todas[0] | {"creado_en": None} == {
        "id": suelta, "regla_id": None, "exitosa": False, "objetivo": "sql,python,json",
        "tiempo_ms": todas[0]["tiempo_ms"], "creado_en": None, "codigo_fuente": E02,
        "errores": 1, "advertencias": 0, "codigos": ["SEM002"],
    }  # fmt: skip

    historial = cliente.get(f"{API}/compilaciones", params={"regla_id": rid}).json()
    assert [c["exitosa"] for c in historial] == [False, True]  # la edición con error y la original
    assert {c["regla_id"] for c in historial} == {rid}
    assert len(cliente.get(f"{API}/compilaciones", params={"limite": 1}).json()) == 1


def test_compilaciones_de_regla_inexistente_es_404(cliente: TestClient) -> None:
    r = cliente.get(f"{API}/compilaciones", params={"regla_id": 999999})
    assert r.status_code == 404
    assert _error(r)["codigo"] == "REGLA_NO_ENCONTRADA"


@pytest.mark.parametrize("limite", [0, 501])
def test_limite_de_compilaciones_fuera_de_rango_es_422(cliente: TestClient, limite: int) -> None:
    assert cliente.get(f"{API}/compilaciones", params={"limite": limite}).status_code == 422


def test_simulacion_devuelve_una_muestra_con_la_regla_aplicada(cliente: TestClient) -> None:
    rid = cliente.post(f"{API}/reglas", json={"nombre": "Ref", "codigo_fuente": REFERENCIA}).json()[
        "id"
    ]
    cliente.post(f"{API}/reglas/{rid}/activar")
    muestra = cliente.post(f"{API}/simulaciones", json={"n_transacciones": 2000}).json()["muestra"]
    assert len(muestra) == 20
    assert [m["tx_id"] for m in muestra] == sorted(m["tx_id"] for m in muestra)
    bloqueadas = [m for m in muestra if m["decision"] == "BLOQUEAR"]
    assert bloqueadas and all(m["regla_id"] == rid for m in bloqueadas)
    assert all(m["regla"] == "Monto atipico extranjero" for m in bloqueadas)
    assert all(
        m["regla_id"] is None and m["regla"] is None for m in muestra if m["decision"] == "PERMITIR"
    )
    assert {"monto_tx", "pais_origen", "es_fraude_simulado"} <= set(muestra[0])
