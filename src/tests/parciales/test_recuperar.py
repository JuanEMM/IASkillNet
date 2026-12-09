from types import SimpleNamespace

from servicio.cadena import opciones_de_busqueda, recuperar


def documento(fuente, texto):
    return SimpleNamespace(page_content=texto, metadata={"fuente": fuente, "fecha": "2026-01-01"})


def test_pregunta_por_el_rut_trae_el_fragmento_de_validacion():
    textos = [f["texto"] for f in recuperar("Como se valida el RUT?")]
    assert textos == ["La patente y el RUT se validan por codigo antes de registrar el ingreso."]


def test_pregunta_por_la_hora_trae_el_procedimiento_de_ingreso():
    fragmentos = recuperar("Quien registra la hora?")
    assert [f["fuente"] for f in fragmentos] == ["procedimiento_ingreso.md"]


def test_pregunta_fuera_de_los_documentos_no_trae_nada():
    assert recuperar("Cual es el menu del casino?") == []


def test_una_palabra_que_solo_contiene_la_clave_no_trae_nada():
    for pregunta in (
        "cuál es el horario del casino de la planta",
        "Cual es la ruta del camion?",
        "Que camiones hay ahora en planta?",
    ):
        assert recuperar(pregunta) == [], pregunta


def test_no_distingue_mayusculas():
    assert recuperar("CONTINGENCIA") == recuperar("contingencia")


def test_la_api_que_no_esta_respondiendo_trae_la_contingencia():
    for pregunta in ("¿Qué hago si la API no está respondiendo?", "El modelo no respondió, ¿qué hago?"):
        assert [f["fuente"] for f in recuperar(pregunta)] == ["contingencia.md"]


def test_placa_trae_el_fragmento_de_validacion():
    assert [f["fuente"] for f in recuperar("Como se revisan las placas?")] == ["validacion_datos.md"]


def test_la_pregunta_por_hoy_filtra_por_la_fecha_del_dia():
    pedidos = []

    def espia(pregunta, opciones):
        pedidos.append(opciones)
        return []

    recuperar("que camiones ingresaron HOY", buscar=espia, hoy="2026-12-03")
    assert pedidos == [{"k": 10, "filter": {"fecha": "2026-12-03"}}]


def test_otra_pregunta_pide_tres_documentos_sin_filtro():
    assert opciones_de_busqueda("como se registra la salida", "2026-12-03") == {"k": 3}


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    def buscar(pregunta, opciones):
        return [documento("a.md", "uno"), documento("ingreso-0007", "dos")]

    resultados = [
        recuperar("cualquier pregunta", buscar=buscar),
        recuperar("rut y hora"),
        recuperar("algo que no esta"),
    ]
    for fragmentos in resultados:
        assert isinstance(fragmentos, list)
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_limitacion_lim_01_no_distingue_el_tema():
    """Documenta lo que hace hoy: ver docs/limitaciones.md."""
    assert [f["fuente"] for f in recuperar("A que hora abre el casino?")] == ["procedimiento_ingreso.md"]


def test_limitacion_lim_02_no_responde_sobre_ingresos():
    """Documenta lo que no hace: ver docs/limitaciones.md."""
    assert recuperar("cuando ingreso el camion BXKL45") == []
