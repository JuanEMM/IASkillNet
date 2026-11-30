"""Version 1: el endpoint sin tipos (Bloque 35, leccion 2). Funciona, pero no tiene contrato."""
import uuid

from fastapi import FastAPI

app = FastAPI(title="Servicio de porteria", version="0.1.0")

PROCEDIMIENTO = {
    "atributo": "dato_con_calidad_baja",
    "valor": "si la calidad de un dato es menor a 4, el guardia lo confirma a mano "
             "antes de registrar el ingreso",
    "calidad": 5,
    "fuente": "validacion_datos.md",
}


@app.post("/consultas")
def consultar(datos: dict):
    pregunta = datos["pregunta"]
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    if "calidad" in pregunta.lower():
        return {"trace_id": trace_id, "items": [PROCEDIMIENTO], "fuentes": ["validacion_datos.md"]}
    return {"trace_id": trace_id, "items": [], "fuentes": []}
