"""Version 3: descripciones, ejemplos y agrupacion (Bloque 35, leccion 2)."""
import uuid

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Servicio de porteria",
    version="0.1.0",
    description="Responde sobre los procedimientos de porteria y los ingresos de camiones.",
)


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta del guardia o del supervisor, en lenguaje natural.",
        examples=["que pasa si la calidad de un dato es menor a 4"],
    )


class Item(BaseModel):
    atributo: str = Field(description="Nombre corto del dato, en minusculas con guion bajo.")
    valor: str = Field(description="El dato o la regla tomada de la fuente.")
    calidad: int = Field(description="Confianza del dato, de 1 a 5.")
    fuente: str = Field(description="Documento o registro de donde sale el dato.")


class Respuesta(BaseModel):
    trace_id: str = Field(description="Identificador de la peticion, el mismo de los logs.")
    items: list[Item] = Field(
        description="Datos encontrados con su fuente; vacia si los documentos no cubren la pregunta."
    )
    fuentes: list[str] = Field(description="Documentos que respaldan la respuesta; vacia si no hay.")


PROCEDIMIENTO = Item(
    atributo="dato_con_calidad_baja",
    valor="si la calidad de un dato es menor a 4, el guardia lo confirma a mano "
          "antes de registrar el ingreso",
    calidad=5,
    fuente="validacion_datos.md",
)


@app.post(
    "/consultas",
    response_model=Respuesta,
    summary="Consultar procedimientos e ingresos",
    tags=["consultas"],
)
def consultar(consulta: Consulta):
    """Recibe una pregunta y devuelve los datos encontrados con su fuente.

    Si los documentos no cubren la pregunta, la lista de items
    y la de fuentes van vacias.
    """
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    if "calidad" in consulta.pregunta.lower():
        return Respuesta(trace_id=trace_id, items=[PROCEDIMIENTO], fuentes=["validacion_datos.md"])
    return Respuesta(trace_id=trace_id, items=[], fuentes=[])
