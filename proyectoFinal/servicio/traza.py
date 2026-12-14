"""El flujo en vivo que muestra la consola.

Los eventos viven en memoria y se pierden al reiniciar. A los registros (stdout) solo salen
nombres, cantidades y tiempos. El texto de la pregunta y de los fragmentos se guarda aparte, en
memoria, y solo si la consola puede mostrarlo (config.consola_muestra_texto).
"""
import json
import logging
import sys
import threading
import uuid
from collections import deque
from datetime import datetime

from servicio import config

logger = logging.getLogger("portal")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _salida = logging.StreamHandler(sys.stdout)
    _salida.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(_salida)
logger.propagate = False

_eventos = deque(maxlen=500)
_candado = threading.Lock()
_ultimo = 0


def nuevo_id():
    return "trace-" + uuid.uuid4().hex[:8]


def anotador(trace_id):
    """Devuelve anotar(paso, texto=None, **detalle) para una peticion."""

    def anotar(paso, texto=None, **detalle):
        global _ultimo
        detalle = {k: v for k, v in detalle.items() if v is not None}
        logger.info(json.dumps({"evento": paso, "trace_id": trace_id, **detalle}, ensure_ascii=False))
        with _candado:
            _ultimo += 1
            evento = {"n": _ultimo, "hora": datetime.now().strftime("%H:%M:%S"),
                      "trace_id": trace_id, "paso": paso, "detalle": detalle}
            if texto and config.consola_muestra_texto():
                evento["texto"] = texto[:900]
            _eventos.append(evento)

    return anotar


def desde(n):
    """Los eventos posteriores al numero n, y el ultimo numero entregado."""
    with _candado:
        # si el servicio se reinicio, quien pregunta trae un numero mayor: se le manda todo
        if n > _ultimo:
            n = 0
        return [e for e in _eventos if e["n"] > n], _ultimo
