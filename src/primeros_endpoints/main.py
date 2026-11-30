"""Primeros endpoints del servicio de porteria (Bloque 35, leccion 1).

Version de aprendizaje con datos simulados y sin modelo. El servicio real, en tres capas,
esta en src/servicio/.

Arranque, desde src/primeros_endpoints/:
    uvicorn main:app --reload
"""
import uuid

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Servicio de porteria", version="0.1.0")


@app.get("/salud")
def salud():
    return {"estado": "ok"}


# Ingresos de hoy simulados: los mismos camiones de INGRESOS_EJEMPLO en src/datos_porteria.py
INGRESOS_HOY = {
    "BXKL45": {"guia": "100231", "ingreso": "07:40", "carga": "fruta fresca", "salida": None},
    "CPRT72": {"guia": "100232", "ingreso": "08:15", "carga": "cajas de vino", "salida": None},
    "DFGH18": {"guia": "100233", "ingreso": "09:05", "carga": "cemento en sacos", "salida": "11:50"},
    "HJKL93": {"guia": "100234", "ingreso": "10:30", "carga": "electrodomesticos", "salida": None},
    "LMNB64": {"guia": "100235", "ingreso": "11:20", "carga": "maderas", "salida": None},
    "RSTV27": {"guia": "100236", "ingreso": "12:10", "carga": "productos lacteos", "salida": None},
}


@app.get("/ingresos/{patente}")
def estado_ingreso(patente: str, detalle: bool = False):
    ingreso = INGRESOS_HOY.get(patente.upper())
    if ingreso is None:
        estado = "sin informacion"
    elif ingreso["salida"]:
        estado = f"ingreso {ingreso['ingreso']}, salida {ingreso['salida']}"
    else:
        estado = f"en planta desde las {ingreso['ingreso']}, sin salida registrada"
    respuesta = {"patente": patente.upper(), "estado": estado}
    if detalle:
        respuesta["simulado"] = True
        if ingreso:
            respuesta.update(guia=ingreso["guia"], carga=ingreso["carga"])
    return respuesta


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


@app.post("/consultas", response_model=Respuesta)
def consultar(consulta: Consulta):
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    if "calidad" in consulta.pregunta.lower():
        item = Item(
            atributo="dato_con_calidad_baja",
            valor="si la calidad de un dato es menor a 4, el guardia lo confirma "
                  "a mano antes de registrar el ingreso",
            calidad=5,
            fuente="validacion_datos.md",
        )
        return Respuesta(trace_id=trace_id, items=[item], fuentes=["validacion_datos.md"])
    return Respuesta(trace_id=trace_id, items=[], fuentes=[])
