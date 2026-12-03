"""La validacion por codigo de los datos extraidos de una guia (RF-02), con items escritos a mano."""
from servicio.esquemas import DatoGuia
from servicio.logica import validar_dato


def pide_confirmacion(atributo, valor, calidad=5):
    return validar_dato({"atributo": atributo, "valor": valor, "calidad": calidad})["requiere_confirmacion"]


def test_un_rut_y_una_patente_validos_no_piden_confirmacion():
    assert pide_confirmacion("rut_chofer", "12.345.678-5") is False
    assert pide_confirmacion("patente", "BXKL45") is False


def test_un_digito_verificador_malo_pide_confirmacion():
    assert pide_confirmacion("rut_chofer", "12.345.678-9") is True


def test_una_patente_mal_formada_pide_confirmacion():
    assert pide_confirmacion("patente", "ABC") is True


def test_la_calidad_menor_a_4_pide_confirmacion():
    assert pide_confirmacion("carga", "fruta fresca", calidad=3) is True
    assert pide_confirmacion("carga", "fruta fresca", calidad=4) is False


def test_una_ruta_no_se_valida_como_rut():
    assert pide_confirmacion("ruta", "Rancagua a Santiago") is False


def test_la_calidad_fuera_de_rango_se_recorta():
    assert validar_dato({"calidad": 9})["calidad"] == 5
    assert validar_dato({"calidad": None})["calidad"] == 1


def test_contrato_el_dato_cumple_el_esquema_de_la_respuesta():
    entradas = [{}, {"atributo": "rut", "valor": 5, "calidad": "4"}, {"atributo": "carga", "calidad": 2.6}]
    for entrada in entradas:
        dato = validar_dato(entrada)
        assert set(dato) == set(DatoGuia.model_fields)
        DatoGuia.model_validate(dato, strict=True)
