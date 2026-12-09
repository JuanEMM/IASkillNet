"""Las funciones de la prueba de transferencia (Bloque 45).

Los datos de estas pruebas son de mentira y solo existen aqui: la sesion real se anota en
src/transferencia.py.
"""
import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v

PASADA = {"numero": 1, "minutos": 30, "preguntas_al_autor": 0, "llego_a_respuesta": True}
OBSERVACION = {"id": "T-99", "pasada": 1, "momento": "prueba", "que_paso": "dato de prueba",
               "pregunto": False, "causa": "producto", "arreglo": "ninguno",
               "ref": "LIM-99", "estado": "declarada"}


def con_datos(monkeypatch, pasadas, observaciones):
    monkeypatch.setattr(t, "PASADAS", pasadas)
    monkeypatch.setattr(t, "OBSERVACIONES", observaciones)


def test_la_meta_exige_tiempo_y_cero_preguntas():
    assert reg.cumple(PASADA)
    assert not reg.cumple({**PASADA, "minutos": 31})
    assert not reg.cumple({**PASADA, "preguntas_al_autor": 1})
    assert not reg.cumple({**PASADA, "llego_a_respuesta": False})


def test_sin_sesion_ninguna_regla_pasa_en_vacio(monkeypatch):
    con_datos(monkeypatch, [], [])
    for regla in (v.estructura, v.meta_cumplida, v.preguntas_coherentes,
                  v.arreglos_aplicados, v.productos_declarados):
        ok, evidencia = regla()
        assert not ok
        assert "pendiente" in evidencia


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    con_datos(monkeypatch, [{**PASADA, "preguntas_al_autor": 5}], [OBSERVACION])
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    con_datos(monkeypatch, [PASADA], [{**OBSERVACION, "ref": "pendiente"}])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert "T-99" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    con_datos(monkeypatch, [PASADA], [OBSERVACION])
    antes = reg.huella()
    con_datos(monkeypatch, [PASADA], [{**OBSERVACION, "que_paso": "otra cosa"}])
    assert reg.huella() != antes


def test_el_registro_sin_sesion_se_declara_pendiente(tmp_path, monkeypatch):
    con_datos(monkeypatch, [], [])
    monkeypatch.setattr(reg, "REGISTRO", tmp_path / "prueba.md")
    reg.escribir_registro()
    texto = (tmp_path / "prueba.md").read_text(encoding="utf-8")
    assert "PENDIENTE" in texto
    assert "## Pasadas" not in texto


def test_una_sesion_simulada_se_rotula(tmp_path, monkeypatch, capsys):
    con_datos(monkeypatch, [PASADA], [OBSERVACION])
    monkeypatch.setattr(t, "SIMULADA", True)
    monkeypatch.setattr(reg, "REGISTRO", tmp_path / "prueba.md")
    reg.escribir_registro()
    assert "**SIMULACION.**" in (tmp_path / "prueba.md").read_text(encoding="utf-8")
    v.main()
    salida = capsys.readouterr().out
    assert "SIMULACION" in salida
    assert "(datos simulados)" in salida
