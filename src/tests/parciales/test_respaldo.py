"""La eleccion del modelo y su respaldo (Bloque 41).

Tres grupos: la eleccion, el contrato de cada implementacion y la salud del servicio. El
contrato del modelo real solo corre si GEMINI_API_KEY esta en el entorno (llama a Gemini);
si no, se omite diciendo por que.
"""
import json

import pytest

from servicio import logica, respaldo
from servicio.cadena import ModeloSimulado, construir_prompt
from servicio.respaldo import ModeloNoDisponible, ModeloReal, ModeloRespaldo, elegir_modelo

VARIABLES = ("MODELO", "PERMITIR_RESPALDO", "GEMINI_API_KEY")
PREGUNTA = "Como se valida el RUT?"
PROMPT = construir_prompt(PREGUNTA, [{
    "fuente": "validacion_datos.md",
    "texto": "La patente y el RUT se validan por codigo antes de registrar el ingreso.",
}])
VACIO = construir_prompt("Cual es el menu del casino?", [])


@pytest.fixture
def entorno_limpio(monkeypatch):
    for nombre in VARIABLES:
        monkeypatch.delenv(nombre, raising=False)
    return monkeypatch


# --- Eleccion del modelo ---


def test_sin_clave_y_sin_pedirlo_no_hay_modelo_pero_no_falla(entorno_limpio):
    assert elegir_modelo().nombre == "ninguno"


def test_por_omision_con_clave_atiende_el_real(entorno_limpio):
    entorno_limpio.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert elegir_modelo().nombre == "real"


def test_el_simulado_atiende_si_se_pide(entorno_limpio):
    entorno_limpio.setenv("MODELO", "simulado")
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(entorno_limpio):
    entorno_limpio.setenv("MODELO", "real")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


@pytest.mark.parametrize("pedido", ["", "real"])
def test_el_respaldo_solo_entra_si_alguien_lo_permite(entorno_limpio, pedido):
    entorno_limpio.setenv("MODELO", pedido)
    entorno_limpio.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_afecta_si_se_pide_el_simulado(entorno_limpio):
    entorno_limpio.setenv("MODELO", "simulado")
    entorno_limpio.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_permitir_el_respaldo_no_reemplaza_a_un_real_disponible(entorno_limpio):
    entorno_limpio.setenv("GEMINI_API_KEY", "clave-de-prueba")
    entorno_limpio.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "real"


def test_con_clave_pero_sin_cliente_integrado_sigue_sin_estar_listo(entorno_limpio):
    entorno_limpio.setenv("MODELO", "real")
    entorno_limpio.setenv("GEMINI_API_KEY", "clave-de-prueba")
    entorno_limpio.setattr(respaldo, "CLIENTE_INTEGRADO", False)
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "cliente" in str(error.value)
    assert "clave-de-prueba" not in str(error.value)


def test_un_valor_mal_escrito_no_cae_en_el_simulado(entorno_limpio):
    entorno_limpio.setenv("MODELO", "reall")
    with pytest.raises(ModeloNoDisponible):
        elegir_modelo()


def test_el_modelo_real_sin_clave_no_genera(entorno_limpio):
    with pytest.raises(ModeloNoDisponible):
        ModeloReal().generar(PROMPT)


# --- Contrato: las mismas pruebas para cada implementacion ---


def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto_con_items(modelo):
    texto = modelo.generar(PROMPT)
    assert isinstance(texto, str)
    items = json.loads(texto)["items"]
    assert items
    for item in items:
        assert {"atributo", "valor", "calidad", "fuente"} <= set(item)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_no_inventa_datos(modelo):
    assert json.loads(modelo.generar(VACIO))["items"] == []


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}


# --- La salud y las consultas lo dejan a la vista ---


@pytest.fixture
def api(monkeypatch):
    """El cliente en proceso con el entorno limpio. Importar main carga el .env: va primero."""
    from fastapi.testclient import TestClient

    from servicio.main import app

    for nombre in VARIABLES:
        monkeypatch.delenv(nombre, raising=False)
    monkeypatch.setattr(logica, "_rag", None)
    return TestClient(app, raise_server_exceptions=False)


def test_salud_dice_que_modelo_atiende(api, monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    r = api.get("/salud")
    assert (r.status_code, r.json()["modelo_activo"]) == (200, "simulado")


def test_salud_marca_el_respaldo_cuando_atiende(api, monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    r = api.get("/salud")
    assert (r.status_code, r.json()["modelo_activo"]) == (200, "respaldo")


def test_salud_falla_con_503_si_se_pide_el_real_sin_clave_ni_permiso(api, monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    r = api.get("/salud")
    assert r.status_code == 503
    assert (r.json()["estado"], r.json()["modelo_activo"]) == ("error", "ninguno")


def test_sin_clave_y_sin_pedir_nada_el_servicio_sigue_arrancando(api):
    r = api.get("/salud")
    assert (r.status_code, r.json()["modelo_activo"]) == (200, "ninguno")
    r = api.post("/consultas", json={"pregunta": PREGUNTA})
    assert (r.status_code, r.json()["codigo"]) == (503, "configuracion_incompleta")


def test_consultar_sin_modelo_ni_permiso_responde_503_claro(api, monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    r = api.post("/consultas", json={"pregunta": PREGUNTA})
    assert (r.status_code, r.json()["codigo"]) == (503, "modelo_no_disponible")
    assert "GEMINI_API_KEY" in r.json()["mensaje"]


def test_consultar_con_respaldo_responde_con_su_fuente(api, monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    r = api.post("/consultas", json={"pregunta": PREGUNTA})
    assert (r.status_code, r.json()["fuentes"]) == (200, ["validacion_datos.md"])
