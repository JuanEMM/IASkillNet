"""El ingreso de hoy por patente, sobre los datos simulados de datos_porteria.py (sin dobles)."""
from servicio.esquemas import EstadoIngreso
from servicio.logica import ingreso_de_hoy


def test_un_camion_que_sigue_en_planta():
    ingreso = ingreso_de_hoy("BXKL45")
    assert (ingreso["guia"], ingreso["hora_ingreso"], ingreso["en_planta"]) == ("100231", "07:40", True)


def test_un_camion_que_ya_salio():
    ingreso = ingreso_de_hoy("DFGH18")
    assert (ingreso["hora_salida"], ingreso["en_planta"]) == ("11:50", False)


def test_acepta_la_patente_en_minusculas():
    assert ingreso_de_hoy("bxkl45") == ingreso_de_hoy("BXKL45")


def test_un_camion_que_solo_ingreso_ayer_no_aparece():
    assert ingreso_de_hoy("TVWX81") is None


def test_no_corrige_patentes_mal_escritas():
    assert ingreso_de_hoy("BXKL-45") is None


def test_contrato_el_ingreso_trae_los_campos_de_la_api_o_es_none():
    for patente in ("BXKL45", "DFGH18", "TVWX81", "ZZZZ99"):
        ingreso = ingreso_de_hoy(patente)
        if ingreso is not None:
            assert set(ingreso) == set(EstadoIngreso.model_fields)
            EstadoIngreso.model_validate(ingreso, strict=True)
