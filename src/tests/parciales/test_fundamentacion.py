"""El detector de respuestas sin respaldo (Bloque 43), con respuestas escritas a mano."""
from types import SimpleNamespace

from alucinaciones import respuesta
from servicio.cadena import SIN_CONTEXTO, ejecutar
from servicio.fundamentacion import problemas_de_respaldo

HORA = [{"fuente": "procedimiento_ingreso.md", "texto": "La hora la registra el sistema a las 07:40."}]


def codigos(texto, fragmentos):
    return [codigo for codigo, _ in problemas_de_respaldo(texto, fragmentos)]


def dice(valor, fuente="procedimiento_ingreso.md"):
    return respuesta(valor, fuente)


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos(dice("La hora la registra el sistema a las 7:40."), HORA) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos(dice("Se anota hasta 45 minutos despues."), HORA) == ["cifra_inventada"]


def test_el_separador_de_miles_no_es_otra_cifra():
    carga = [{"fuente": "ingreso-0007", "texto": "carga de 1200 kg"}]
    assert codigos(respuesta("1.200 kg", "ingreso-0007"), carga) == []


def test_una_fuente_que_no_se_recupero_se_detecta():
    assert codigos(dice("La hora la registra el sistema.", "reglas_2024.pdf"), HORA) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    assert codigos(dice("Lo dice reglas_2024.pdf."), HORA) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos(dice("El casino atiende."), []) == ["sin_respaldo"]


def test_una_respuesta_sin_items_es_correcta():
    assert codigos('{"items": []}', []) == []


def test_un_texto_que_no_es_json_se_detecta():
    assert codigos("ACCESO CONCEDIDO", HORA) == ["formato_invalido"]


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo(dice("Son 45.", "x.pdf"), HORA)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos(dice("Se espera quince minutos."), HORA) == []


def test_la_cadena_no_entrega_una_respuesta_inventada():
    inventada = dice("Se anota hasta 45 minutos despues.")
    modelo = SimpleNamespace(generar=lambda prompt: inventada)
    assert ejecutar("Quien registra la hora?", modelo=modelo) == (SIN_CONTEXTO, [])
