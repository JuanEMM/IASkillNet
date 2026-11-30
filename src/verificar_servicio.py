"""Verifica el servicio contra los criterios de aceptacion de la ficha (Bloque 35).

Uso, desde la raiz del repositorio:
    python src/verificar_servicio.py
DOC-1 y DOC-2 no llaman al modelo. CA-01 a CA-06 usan Gemini (GEMINI_API_KEY en .env y
conexion): son 4 llamadas, porque los criterios que envian lo mismo reutilizan la respuesta.
DOC-3, ERR-1 a ERR-9 e ING-1 (Bloque 36) tampoco llaman al modelo.
Termina con codigo 0 si todo se cumple y con 1 si algo falla.
"""
from functools import lru_cache

from fastapi.testclient import TestClient

from servicio import logica
from servicio.esquemas import GUIA_EJEMPLO
from servicio.main import app

cliente = TestClient(app)

# Guias de prueba de la ficha: G-01 es valida; G-02 es igual pero con el digito verificador del RUT malo
G01 = GUIA_EJEMPLO
G02 = GUIA_EJEMPLO.replace("12.345.678-5", "12.345.678-9")
PREGUNTA_PATENTE = "cuando ingreso el camion BXKL45"
PREGUNTA_FUERA = "cual es el horario del casino de la planta"
MODELOS = (
    "Consulta", "Item", "RespuestaConsulta", "Guia", "DatoGuia", "RespuestaExtraccion",
    "EstadoIngreso", "CampoInvalido", "ErrorRespuesta",
)


def esquema():
    return cliente.get("/openapi.json").json()


@lru_cache
def extraer(texto):
    r = cliente.post("/extracciones", json={"texto": texto})
    return r.status_code, r.json()


@lru_cache
def consultar(pregunta):
    r = cliente.post("/consultas", json={"pregunta": pregunta})
    return r.status_code, r.json()


def dato(items, es_el_dato):
    return next((i for i in items if es_el_dato(i["atributo"])), None)


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in MODELOS
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


# ---------- Errores (Bloque 36): ninguna de estas comprobaciones llama al modelo
def campos_del_error(r):
    return [c["campo"] for c in r.json().get("campos") or []]


def err_vacia():
    r = cliente.post("/consultas", json={"pregunta": "   "})
    ok = r.status_code == 422 and r.json()["codigo"] == "entrada_invalida" and "pregunta" in campos_del_error(r)
    return ok, f"{r.status_code} {r.json()}"


def err_larga():
    r = cliente.post("/consultas", json={"pregunta": "x" * 600})
    ok = r.status_code == 422 and "at most 500 characters" in r.text
    return ok, f"{r.status_code} {r.json()['campos']}"


def err_no_json():
    r = cliente.post("/consultas", content='{"pregunta": ', headers={"Content-Type": "application/json"})
    ok = r.status_code == 422 and campos_del_error(r) == ["cuerpo"]
    return ok, f"{r.status_code} {r.json()['campos']}"


def err_no_repite_entrada():
    guia_corta = "RUT 12.345.678-5"
    r = cliente.post("/extracciones", json={"texto": guia_corta})
    ok = r.status_code == 422 and "12.345.678-5" not in r.text
    return ok, f"{r.status_code}, el RUT {'no ' if ok else ''}aparece en el error"


def err_patente_mal_formada():
    r = cliente.get("/ingresos/ABC")
    ok = r.status_code == 422 and campos_del_error(r) == ["patente"]
    return ok, f"{r.status_code} {r.json()['campos']}"


def err_patente_sin_ingreso():
    r = cliente.get("/ingresos/ZZZZ99")
    ok = r.status_code == 404 and r.json()["codigo"] == "no_encontrado" and "ZZZZ99" in r.json()["mensaje"]
    return ok, f"{r.status_code} {r.json()}"


def err_metodo():
    r = cliente.get("/consultas")
    ok = r.status_code == 405 and r.json()["codigo"] == "metodo_no_permitido"
    return ok, f"{r.status_code} {r.json()}"


def _con_responder(reemplazo, prueba):
    """Cambia logica.responder por una funcion que falla, ejecuta la prueba y lo restaura."""
    original = logica.responder
    logica.responder = reemplazo
    try:
        return prueba(TestClient(app, raise_server_exceptions=False))
    finally:
        logica.responder = original


def err_interno_sin_detalle():
    def falla(pregunta):
        raise RuntimeError("detalle interno de prueba")

    def prueba(c):
        r = c.post("/consultas", json={"pregunta": "Hola, que tal?"})
        ok = r.status_code == 500 and r.json()["codigo"] == "error_interno" and "detalle interno" not in r.text
        return ok, f"{r.status_code} {r.json()}"

    return _con_responder(falla, prueba)


def err_modelo_no_disponible():
    def caido(pregunta):
        raise TimeoutError("modelo no disponible temporalmente (503)")

    def prueba(c):
        r = c.post("/consultas", json={"pregunta": "Hola, que tal?"})
        ok = r.status_code == 503 and r.json()["codigo"] == "modelo_no_disponible"
        return ok, f"{r.status_code} {r.json()['codigo']}"

    return _con_responder(caido, prueba)


def errores_documentados():
    paths = esquema()["paths"]
    declarados = {p: sorted(v[next(iter(v))]["responses"]) for p, v in paths.items()}
    esperados = {
        "/salud": ["200"],
        "/extracciones": ["200", "422", "503"],
        "/consultas": ["200", "422", "503"],
        "/ingresos/{patente}": ["200", "404", "422"],
    }
    return declarados == esperados, f"{declarados}"


def ing_bxkl45():
    r = cliente.get("/ingresos/bxkl45")
    datos = r.json()
    ok = r.status_code == 200 and datos["fuente"] == "ingreso-0007" and datos["hora_ingreso"] == "07:40"
    return ok, f"{r.status_code} {datos}"


# ---------- Criterios de aceptacion de la ficha (usan Gemini)
def ca_01():
    estado, datos = extraer(G01)
    items = datos.get("items", [])
    ok = (
        estado == 200
        and "dateInput" in datos
        and len(items) > 0
        and all(i["atributo"] and i["valor"] and 1 <= i["calidad"] <= 5 for i in items)
    )
    return ok, f"estado {estado}, {len(items)} items, campos {sorted(datos)}"


def ca_02():
    _, datos = extraer(G01)
    rut = dato(datos["items"], logica.es_rut)
    patente = dato(datos["items"], logica.es_patente)
    ok = bool(rut and patente) and not rut["requiere_confirmacion"] and not patente["requiere_confirmacion"]
    return ok, (
        f"RUT {rut and rut['valor']} -> {rut and rut['requiere_confirmacion']}, "
        f"patente {patente and patente['valor']} -> {patente and patente['requiere_confirmacion']}"
    )


def ca_03():
    _, datos = extraer(G02)
    rut = dato(datos["items"], logica.es_rut)
    ok = bool(rut) and rut["requiere_confirmacion"]
    return ok, f"RUT {rut and rut['valor']} -> requiere_confirmacion {rut and rut['requiere_confirmacion']}"


def ca_04():
    estado, datos = consultar(PREGUNTA_PATENTE)
    ok = estado == 200 and {"trace_id", "items"} <= set(datos)
    return ok, f"estado {estado}, campos {sorted(datos)}"


def ca_05():
    _, datos = consultar(PREGUNTA_PATENTE)
    citas = [i for i in datos["items"] if i["fuente"] == "ingreso-0007"]
    ok = any("07:40" in i["valor"] for i in citas)
    return ok, f"fuentes citadas: {sorted({i['fuente'] for i in datos['items']})}"


def ca_06():
    _, datos = consultar(PREGUNTA_FUERA)
    return datos["items"] == [], f"items: {datos['items']}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("DOC-3", "errores documentados en cada endpoint", errores_documentados),
    ("ERR-1", "pregunta de solo espacios: 422 entrada_invalida", err_vacia),
    ("ERR-2", "pregunta de 600 caracteres: 422", err_larga),
    ("ERR-3", "cuerpo que no es JSON: 422 en el campo cuerpo", err_no_json),
    ("ERR-4", "el error 422 no repite lo recibido (RUT)", err_no_repite_entrada),
    ("ERR-5", "patente mal formada: 422", err_patente_mal_formada),
    ("ERR-6", "patente sin ingreso hoy: 404 no_encontrado", err_patente_sin_ingreso),
    ("ERR-7", "GET /consultas: 405 metodo_no_permitido", err_metodo),
    ("ERR-8", "excepcion inesperada: 500 sin detalles internos", err_interno_sin_detalle),
    ("ERR-9", "Gemini caido tras reintentos: 503", err_modelo_no_disponible),
    ("ING-1", "ingreso de hoy de BXKL45 (en minusculas)", ing_bxkl45),
    ("CA-01", "extraccion con dateInput e items de calidad 1 a 5", ca_01),
    ("CA-02", "RUT y patente validos no piden confirmacion", ca_02),
    ("CA-03", "RUT con digito verificador malo pide confirmacion", ca_03),
    ("CA-04", "consulta con trace_id e items", ca_04),
    ("CA-05", "BXKL45 citado desde ingreso-0007 a las 07:40", ca_05),
    ("CA-06", "pregunta fuera de los documentos: items vacio", ca_06),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(
        f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas"
    )
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
