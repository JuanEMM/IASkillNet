"""La induccion: nada llega al trabajador sin que alguien lo apruebe."""
from servicio import documentos, induccion


def practica(cliente, seccion="bonos"):
    return cliente.get(f"/induccion/practica?seccion={seccion}").json()


def test_hay_preguntas_iniciales_y_no_traen_la_respuesta(cliente):
    preguntas = practica(cliente)
    assert len(preguntas) == 3 and "correcta" not in preguntas[0]


def test_una_pregunta_nueva_no_se_ve_hasta_aprobarla(cliente):
    nueva = cliente.post("/induccion/preguntas", json={"seccion": "bonos"}).json()
    assert nueva["estado"] == "pendiente" and len(nueva["opciones"]) == 3
    assert nueva["id"] not in [p["id"] for p in practica(cliente)]
    assert nueva["id"] in [p["id"] for p in cliente.get("/induccion/pendientes").json()]

    ruta = f"/induccion/preguntas/{nueva['id']}/decision"
    assert cliente.post(ruta, json={"aprobar": True}).json()["estado"] == "aprobada"
    assert nueva["id"] in [p["id"] for p in practica(cliente)]
    assert cliente.post(ruta, json={"aprobar": True}).status_code == 404  # ya no esta pendiente


def test_descartada_no_se_publica(cliente):
    nueva = cliente.post("/induccion/preguntas", json={"seccion": "beneficios"}).json()
    cliente.post(f"/induccion/preguntas/{nueva['id']}/decision", json={"aprobar": False})
    assert nueva["id"] not in [p["id"] for p in practica(cliente, "beneficios")]


def test_responder_corrige_y_queda_en_el_resumen(cliente):
    bien = cliente.post("/induccion/respuestas", json={"pregunta_id": "bon-p1", "opcion": 0}).json()
    mal = cliente.post("/induccion/respuestas", json={"pregunta_id": "bon-p1", "opcion": 1}).json()
    assert bien["acierto"] and not mal["acierto"] and bien["fuente"] == "bon-1"
    resumen = cliente.get("/induccion/resumen").json()
    bonos = next(s for s in resumen["secciones"] if s["seccion"] == "bonos")
    assert (bonos["respuestas"], bonos["aciertos"]) == (2, 1)
    assert resumen["mas_falladas"][0]["fallos"] == 1


def test_una_cifra_inventada_no_pasa_la_revision():
    articulo = documentos.corpus()["bon-1"]
    propuesta = {"pregunta": "¿De cuánto es el bono de asistencia?",
                 "opciones": ["Son $99.000 al mes", "No existe", "Depende del cargo"],
                 "correcta": 0, "explicacion": "Son $99.000 al mes."}
    assert "usa una cifra que no esta en el articulo" in induccion.problemas(propuesta, articulo)


def test_las_preguntas_iniciales_estan_respaldadas(cliente):
    from servicio import almacen

    for p in almacen.preguntas():
        assert induccion.problemas(p, documentos.corpus()[p["articulo_id"]]) == [], p["id"]
