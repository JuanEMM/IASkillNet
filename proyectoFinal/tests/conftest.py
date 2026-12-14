"""Las pruebas usan los documentos inventados del repositorio, sin clave ni red, y guardan el
estado en una carpeta temporal. No dependen del reglamento real ni de un .env."""
import pytest

from servicio import documentos


@pytest.fixture(autouse=True)
def entorno_de_prueba(monkeypatch, tmp_path):
    monkeypatch.setenv("SOLO_EJEMPLO", "1")
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    monkeypatch.setenv("ENTORNO", "desarrollo")
    monkeypatch.setenv("CONSOLA_MUESTRA_TEXTO", "1")
    monkeypatch.setenv("ESTADO_DIR", str(tmp_path / "estado"))
    documentos.olvidar_cache()
    from servicio import buscador

    buscador.indice.cache_clear()
    yield
    documentos.olvidar_cache()
    buscador.indice.cache_clear()


@pytest.fixture
def cliente(monkeypatch):
    from fastapi.testclient import TestClient

    from servicio import main

    return TestClient(main.app)
