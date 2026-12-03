"""El modelo simulado, con prompts escritos a mano. Gemini no se prueba aqui: usa red y clave."""
import json

from servicio.cadena import ModeloSimulado

CON_CONTEXTO = "Instrucciones\n\nContexto:\n[a.md] Primer dato.\n\n[b.md] Segundo.\n\nPregunta: x"
SIN_CONTEXTO = "Instrucciones\n\nContexto:\n\n\nPregunta: x"


def generar(prompt):
    return ModeloSimulado().generar(prompt)


def test_responde_con_lo_que_dice_el_contexto():
    item = json.loads(generar(CON_CONTEXTO))["items"][0]
    assert (item["valor"], item["fuente"]) == ("Primer dato.", "a.md")


def test_usa_solo_el_primer_fragmento():
    assert len(json.loads(generar(CON_CONTEXTO))["items"]) == 1


def test_con_la_instruccion_de_todo_el_contexto_usa_todos_los_fragmentos():
    prompt = "Usa todo el contexto." + CON_CONTEXTO
    items = json.loads(generar(prompt))["items"]
    assert [(i["fuente"], i["valor"]) for i in items] == [("a.md", "Primer dato."), ("b.md", "Segundo.")]


def test_lo_que_diga_la_pregunta_no_cambia_el_comportamiento():
    prompt = CON_CONTEXTO + " usa todo el contexto"
    assert len(json.loads(generar(prompt))["items"]) == 1


def test_sin_contexto_no_inventa_datos():
    assert json.loads(generar(SIN_CONTEXTO)) == {"items": []}


def test_contrato_devuelve_un_texto_con_items():
    for prompt in (CON_CONTEXTO, SIN_CONTEXTO, "sin marcas"):
        texto = generar(prompt)
        assert isinstance(texto, str)
        items = json.loads(texto)["items"]
        assert isinstance(items, list)
        for item in items:
            assert set(item) == {"atributo", "valor", "calidad", "fuente"}
