"""Version 2: los modelos de Pydantic llenan el contrato (Bloque 35, leccion 2)."""
import uuid

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Servicio de porteria", version="0.1.0")


class Consulta(BaseModel):
    pregunta: str


class Item(BaseModel):
    atributo: str
    valor: str
    calidad: int
    fuente: str


class Respuesta(BaseModel):
    trace_id: str
    items: list[Item]
    fuentes: list[str]


PROCEDIMIENTO = Item(
    atributo="dato_con_calidad_baja",
    valor="si la calidad de un dato es menor a 4, el guardia lo confirma a mano "
          "antes de registrar el ingreso",
    calidad=5,
    fuente="validacion_datos.md",
)


@app.post("/consultas", response_model=Respuesta)
def consultar(consulta: Consulta):
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    if "calidad" in consulta.pregunta.lower():
        return Respuesta(trace_id=trace_id, items=[PROCEDIMIENTO], fuentes=["validacion_datos.md"])
    return Respuesta(trace_id=trace_id, items=[], fuentes=[])
