import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir

PREGUNTA = "Como se valida el RUT?"


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "La patente se valida."}


def test_un_fragmento_correcto_cumple_el_contrato():
    exigir(list[Fragmento], [{"fuente": "a.md", "texto": "Hola."}], "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "a.md", "contenido": "Hola."}], "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], [{"fuente": "a.md", "contenido": "SECRETO"}], "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda *args: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA)
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, modelo=ModeloQueDevuelveUnObjeto())
    assert "generar" in str(error.value)
