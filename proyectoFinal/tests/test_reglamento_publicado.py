"""El reglamento que se publica en git: carga completo y no trae datos de nadie."""
import json
import re

from servicio import documentos

PUBLICADO = documentos.DATOS / "reglamento.md"
PREGUNTAS = documentos.DATOS / "preguntas_reglamento.json"


def test_carga_completo_y_sus_preguntas_apuntan_a_articulos_que_existen():
    articulos = {a.id for a in documentos.leer("reglamento", PUBLICADO)}
    assert len(articulos) > 200
    preguntas = json.loads(PREGUNTAS.read_text(encoding="utf-8"))
    assert preguntas and {p["articulo_id"] for p in preguntas} <= articulos


def test_correos_sitios_y_celulares_son_ficticios():
    texto = PUBLICADO.read_text(encoding="utf-8") + PREGUNTAS.read_text(encoding="utf-8")
    correos = re.findall(r"[\w.+-]+@[\w.-]+\w", texto)
    assert correos and all(c.endswith(".example") for c in correos)
    assert all(".example" in w for w in re.findall(r"(?:https?://|www\.)[^\s)]+", texto))
    assert all(n.startswith("9000000") for n in re.findall(r"(?<!\d)9\d{8}(?!\d)", texto))
