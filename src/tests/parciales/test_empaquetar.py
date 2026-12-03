from servicio.cadena import empaquetar


def fragmentos(*fuentes):
    return [{"fuente": f, "texto": "dato"} for f in fuentes]


def test_devuelve_el_texto_del_modelo_y_las_fuentes():
    assert empaquetar("respuesta", fragmentos("a.md")) == ("respuesta", ["a.md"])


def test_no_repite_fuentes():
    _, fuentes = empaquetar("r", fragmentos("b.md", "a.md", "b.md"))
    assert fuentes == ["a.md", "b.md"]


def test_sin_fragmentos_no_hay_fuentes():
    assert empaquetar("r", []) == ("r", [])


def test_contrato_las_fuentes_son_una_lista_de_textos():
    for entrada in ([], fragmentos("a.md"), fragmentos("a.md", "ingreso-0007")):
        texto, fuentes = empaquetar("r", entrada)
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
