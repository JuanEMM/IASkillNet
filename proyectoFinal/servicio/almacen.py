"""Preguntas de la induccion y respuestas, en un archivo JSON.

No se guarda quien responde: solo si acerto. Las preguntas iniciales salen de datos/preguntas.json
y, si existe, de datos/privado/preguntas.json.
"""
import json
import threading
import uuid

from servicio import config, documentos

_candado = threading.RLock()


def _ruta():
    return config.carpeta_estado() / "induccion.json"


def _semillas():
    rutas = [documentos.DATOS / "preguntas.json"]
    # las del reglamento citan articulos por numero: solo sirven con el documento del que salieron
    if documentos.ruta_de("reglamento").parent.name == "privado":
        rutas.append(documentos.DATOS / "privado" / "preguntas.json")
    else:
        rutas.append(documentos.DATOS / "ejemplo" / "preguntas.json")
    preguntas = []
    for ruta in rutas:
        if ruta.is_file():
            preguntas += json.loads(ruta.read_text(encoding="utf-8"))
    articulos = documentos.corpus()
    # una pregunta sobre un articulo que no esta cargado no se puede explicar
    return [{**p, "estado": "aprobada", "origen": "inicial"} for p in preguntas
            if p["articulo_id"] in articulos]


def leer():
    with _candado:
        if _ruta().is_file():
            return json.loads(_ruta().read_text(encoding="utf-8"))
        return {"preguntas": _semillas(), "respuestas": []}


def _guardar(datos):
    _ruta().parent.mkdir(parents=True, exist_ok=True)
    temporal = _ruta().with_suffix(".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    temporal.replace(_ruta())


def preguntas(estado=None, seccion=None):
    return [p for p in leer()["preguntas"]
            if (estado is None or p["estado"] == estado)
            and (seccion is None or p["seccion"] == seccion)]


def pregunta(ident):
    return next((p for p in leer()["preguntas"] if p["id"] == ident), None)


def agregar(nueva):
    with _candado:
        datos = leer()
        nueva = {"id": "preg-" + uuid.uuid4().hex[:8], **nueva}
        datos["preguntas"].append(nueva)
        _guardar(datos)
        return nueva


def actualizar(ident, **cambios):
    with _candado:
        datos = leer()
        for p in datos["preguntas"]:
            if p["id"] == ident:
                p.update(cambios)
                _guardar(datos)
                return p
        return None


def registrar_respuesta(pregunta_id, acierto):
    with _candado:
        datos = leer()
        datos["respuestas"].append({"pregunta_id": pregunta_id, "acierto": acierto})
        _guardar(datos)


def resumen():
    """Aciertos por seccion y las preguntas que mas se fallan."""
    datos = leer()
    por_id = {p["id"]: p for p in datos["preguntas"]}
    secciones = {s: {"seccion": s, "respuestas": 0, "aciertos": 0} for s in documentos.SECCIONES}
    fallos = {}
    for r in datos["respuestas"]:
        p = por_id.get(r["pregunta_id"])
        if p is None:
            continue
        secciones[p["seccion"]]["respuestas"] += 1
        secciones[p["seccion"]]["aciertos"] += r["acierto"]
        total, mal = fallos.get(p["id"], (0, 0))
        fallos[p["id"]] = (total + 1, mal + (not r["acierto"]))
    peores = sorted((i for i, (_, mal) in fallos.items() if mal), key=lambda i: -fallos[i][1])[:5]
    return {
        "secciones": list(secciones.values()),
        "mas_falladas": [{"pregunta": por_id[i]["pregunta"], "fuente": por_id[i]["articulo_id"],
                          "respuestas": fallos[i][0], "fallos": fallos[i][1]} for i in peores],
    }
