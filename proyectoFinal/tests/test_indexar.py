"""El camino real (Chroma y Gemini) con dobles: embeddings y modelo falsos, sin red ni cuota."""
import json
from types import SimpleNamespace

import pytest
from google.genai.errors import APIError
from langchain_core.embeddings import DeterministicFakeEmbedding

import indexar_corpus
from servicio import cadena, rag_real
from servicio.respaldo import ModeloNoDisponible


def envuelto(codigo):
    """Como llega de LangChain: un error propio con el de la API como causa."""
    error = RuntimeError("Error embedding content")
    error.__cause__ = APIError(codigo, {"error": {"message": "x"}})
    return error


@pytest.fixture
def indice(monkeypatch, tmp_path):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-mentira")
    monkeypatch.setattr(rag_real, "INDICE_DIR", tmp_path / "indice")
    monkeypatch.setattr(rag_real, "GoogleGenerativeAIEmbeddings",
                        lambda **_: DeterministicFakeEmbedding(size=32))
    return rag_real


def test_sin_enviar_no_toca_la_api(monkeypatch, capsys):
    monkeypatch.setattr(rag_real, "construir_indice", lambda *a, **k: pytest.fail("envió"))
    assert indexar_corpus.main([]) == 0
    assert "No se envió nada" in capsys.readouterr().out


def test_sin_clave_no_envia(monkeypatch):
    monkeypatch.setattr(rag_real, "construir_indice", lambda *a, **k: pytest.fail("envió"))
    assert indexar_corpus.main(["--enviar"]) == 1


def test_un_429_envuelto_se_reintenta(monkeypatch):
    monkeypatch.setattr(rag_real.time, "sleep", lambda _: None)
    intentos = []

    def funcion():
        intentos.append(1)
        if len(intentos) < 3:
            raise envuelto(429)
        return "ok"

    assert rag_real.con_reintento(funcion) == "ok"


def test_un_429_que_no_pasa_termina_en_timeout(monkeypatch):
    monkeypatch.setattr(rag_real.time, "sleep", lambda _: None)

    def funcion():
        raise envuelto(429)

    with pytest.raises(TimeoutError):
        rag_real.con_reintento(funcion, intentos=2)


def test_un_400_no_se_reintenta():
    intentos = []

    def funcion():
        intentos.append(1)
        raise envuelto(400)

    with pytest.raises(RuntimeError):
        rag_real.con_reintento(funcion)
    assert len(intentos) == 1


def test_sin_indice_se_avisa(indice):
    with pytest.raises(ModeloNoDisponible):
        indice.buscar("bono de asistencia")


def test_indexar_y_buscar_por_seccion(indice):
    total = indice.construir_indice(avisar=lambda _: None)
    assert total > 0
    encontrados = indice.buscar("bono de asistencia", seccion="bonos")
    assert encontrados and all(f["fuente"].startswith("bon-") for f in encontrados)
    # volver a construir no duplica
    assert indice.construir_indice(avisar=lambda _: None) == total
    assert len(indice._almacen().get()["ids"]) == total


def test_la_cadena_con_el_modelo_real_doblado(indice, monkeypatch):
    indice.construir_indice(avisar=lambda _: None)
    fuente = indice.buscar("bono", seccion="bonos")[0]["fuente"]
    item = {"atributo": "bono", "valor": "Revisa el detalle del bono.", "calidad": 5,
            "fuente": fuente}

    class LLMFalso:
        def __init__(self, **_):
            pass

        def invoke(self, prompt):
            return SimpleNamespace(text=json.dumps({"items": [item]}),
                                   usage_metadata={"total_tokens": 10})

    monkeypatch.setattr(rag_real, "ChatGoogleGenerativeAI", LLMFalso)
    resultado, fuentes = cadena.ejecutar("bono", "bonos", modelo=rag_real.ModeloGemini(),
                                         buscar=indice.buscar)
    assert resultado["items"] == [item]
    assert fuente in fuentes
