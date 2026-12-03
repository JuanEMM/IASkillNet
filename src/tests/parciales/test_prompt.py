from servicio.cadena import INSTRUCCIONES, construir_prompt

FRAGMENTOS = [
    {"fuente": "a.md", "texto": "Primer dato."},
    {"fuente": "b.md", "texto": "Segundo dato."},
]


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    prompt = construir_prompt("como se registra la salida", FRAGMENTOS[:1])
    assert "Pregunta: como se registra la salida" in prompt
    assert "[a.md] Primer dato." in prompt


def test_varios_fragmentos_van_en_bloques_separados():
    prompt = construir_prompt("pregunta", FRAGMENTOS)
    assert "Contexto:\n[a.md] Primer dato.\n\n[b.md] Segundo dato.\n\nPregunta:" in prompt


def test_sin_fragmentos_el_contexto_queda_vacio():
    prompt = construir_prompt("pregunta", [])
    assert "Contexto:\n\n\nPregunta: pregunta" in prompt


def test_empieza_con_las_instrucciones_y_la_fecha_indicada():
    prompt = construir_prompt("pregunta", FRAGMENTOS, ahora="2026-12-03T10:00:00-03:00")
    assert prompt.startswith(INSTRUCCIONES)
    assert "Fecha y hora actual: 2026-12-03T10:00:00-03:00" in prompt


def test_contrato_el_prompt_es_un_texto():
    for fragmentos in ([], FRAGMENTOS[:1], FRAGMENTOS):
        assert isinstance(construir_prompt("pregunta", fragmentos), str)
