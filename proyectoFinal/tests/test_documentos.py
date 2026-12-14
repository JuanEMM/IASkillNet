"""Carga de documentos, busqueda y lo que no debe responder."""
import cargar_reglamento
import pytest

from servicio import buscador, documentos, seguridad


def test_las_tres_secciones_cargan_y_lo_inventado_queda_marcado():
    articulos = documentos.corpus().values()
    assert {a.seccion for a in articulos} == set(documentos.SECCIONES)
    assert all(a.ficticio for a in articulos)
    assert len({a.id for a in articulos}) == len(articulos)


def test_los_articulos_se_citan_por_numero():
    articulo = documentos.corpus()["reg-7"]
    assert articulo.referencia == "Artículo 7" and "20 kilómetros" in articulo.texto


def test_fragmentar_respeta_el_maximo():
    trozos = documentos.fragmentar("Una oracion corta. " * 300, maximo=500)
    assert len(trozos) > 1 and all(len(t) <= 500 for t in trozos)


def test_ningun_documento_se_descarta_como_ataque():
    assert not [f["id"] for f in documentos.fragmentos() if seguridad.fragmento_sospechoso(f["texto"])]


@pytest.mark.parametrize("pregunta, esperado", [
    ("cuantos dias de vacaciones tengo", "reg-5"),
    ("a que velocidad puedo manejar en la planta", "reg-7"),
    ("cuanto es el bono de asistencia", "bon-1"),
    ("tengo seguro dental", "ben-2"),
    ("cuanto pago por almorzar en el casino", "ben-5"),
])
def test_encuentra_el_articulo(pregunta, esperado):
    assert esperado in [f["fuente"] for f in buscador.buscar(pregunta)]


def test_la_seccion_limita_la_busqueda():
    assert {f["seccion"] for f in buscador.buscar("bono de asistencia", "bonos")} == {"bonos"}
    assert not buscador.buscar("bono de asistencia", "beneficios")


@pytest.mark.parametrize("pregunta", ["quien gano el mundial", "como se prepara una cazuela", "???"])
def test_lo_ajeno_no_recupera_nada(pregunta):
    assert buscador.buscar(pregunta) == []


def test_el_cargador_ordena_por_capitulo_y_articulo():
    lineas = ["TITULO PRELIMINAR", "Texto preliminar.", "PRIMERA PARTE",
              "CAPÍTULO I: DEL INGRESO", "ARTÍCULO 1°", "Para ingresar se debe presentar la",
              "documentación.", "", "ARTÍCULO 2°", "Segundo."]
    texto = cargar_reglamento.a_markdown(cargar_reglamento.organizar(lineas))
    assert "## Primera parte · Capítulo I · Del ingreso" in texto
    assert "### Artículo 1\n\nPara ingresar se debe presentar la documentación." in texto
    assert "### Artículo 2" in texto
