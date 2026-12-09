"""Si Gemini cae o se agota la cuota, la porteria no se detiene (riesgo de la matriz)."""
from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app


def test_una_caida_del_modelo_responde_503_e_indica_el_ingreso_manual(monkeypatch):
    def caida(pregunta):
        raise TimeoutError("modelo no disponible temporalmente (429)")

    monkeypatch.setattr(logica, "responder", caida)
    cliente = TestClient(app, raise_server_exceptions=False)
    r = cliente.post("/consultas", json={"pregunta": "Como se valida el RUT?"})
    assert (r.status_code, r.json()["codigo"]) == (503, "modelo_no_disponible")
    assert "ingreso manual de contingencia" in r.json()["mensaje"]
