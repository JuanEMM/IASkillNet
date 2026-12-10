"""La capa HTTP del servicio de porteria. Sin logica de negocio: llama a logica.py.

Arranque, desde la raiz del repositorio (ahi estan .env e indice_gate2/):
    uvicorn servicio.main:app --app-dir src --reload
"""
from pathlib import Path as Ruta
from typing import Annotated

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica, respaldo
from servicio.errores import registrar
from servicio.esquemas import (
    Consulta,
    ErrorRespuesta,
    EstadoIngreso,
    Guia,
    RespuestaConsulta,
    RespuestaExtraccion,
)

# Solo para correr en el equipo: pasa el .env de la raiz al entorno, sin exigirlo. En el
# contenedor no hay .env y las variables llegan al arrancarlo; las ya definidas mandan.
load_dotenv(Ruta(__file__).resolve().parents[2] / ".env")

app = FastAPI(
    title="Servicio de porteria",
    version="0.2.0",
    description="Extrae los datos de las guias de transporte y responde consultas sobre los "
                "ingresos de camiones y los procedimientos de porteria, con la fuente de cada dato.",
)
registrar(app)

ENTRADA_INVALIDA = {422: {"model": ErrorRespuesta, "description": "Entrada invalida."}}
NO_ENCONTRADO = {404: {"model": ErrorRespuesta, "description": "La patente no tiene ingreso hoy."}}
MODELO_NO_DISPONIBLE = {
    503: {
        "model": ErrorRespuesta,
        "description": "Gemini no responde tras los reintentos, o el servicio arranco sin su clave: "
                       "usar el ingreso manual de contingencia.",
    }
}
PATENTE = r"^(?:[A-Za-z]{4}\d{2}|[A-Za-z]{2}\d{4})$"


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses={503: {"description": "Se pidio el modelo real, no esta disponible y no se permitio el respaldo."}},
)
def salud():
    """Dice si hay clave del modelo, nunca cual es, y quien atiende las consultas:
    real, simulado, respaldo o ninguno."""
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    datos = {"entorno": config.entorno(), "modelo": modelo}
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as error:
        fallo = {"estado": "error", **datos, "modelo_activo": "ninguno", "motivo": str(error)}
        return JSONResponse(fallo, status_code=503)
    return {"estado": "ok", **datos, "modelo_activo": activo}


@app.post(
    "/extracciones",
    response_model=RespuestaExtraccion,
    tags=["extracciones"],
    summary="Extraer los datos de una guia",
    responses={**ENTRADA_INVALIDA, **MODELO_NO_DISPONIBLE},
)
def extraer(guia: Guia):
    """Extrae los datos de la guia y marca los que el guardia debe confirmar.

    La patente y el RUT se validan por codigo: un dato invalido o con calidad
    menor a 4 trae requiere_confirmacion en true.
    """
    return RespuestaExtraccion(**logica.extraer_guia(guia.texto))


@app.post(
    "/consultas",
    response_model=RespuestaConsulta,
    response_model_exclude_none=True,
    tags=["consultas"],
    summary="Consultar ingresos y procedimientos",
    responses={**ENTRADA_INVALIDA, **MODELO_NO_DISPONIBLE},
)
def consultar(consulta: Consulta):
    """Devuelve los datos encontrados en los procedimientos y en los registros de ingreso.

    Cada item trae su fuente. Si los documentos no cubren la pregunta, items va vacia.
    Una respuesta vacia no es un si ni un no: no se encontro un texto que la responda. Con
    MODELO=simulado la busqueda es por palabras y puede salir vacia aunque haya un texto sobre
    el tema, si se pregunta de otra forma.
    En un procedimiento, la fuente es la etiqueta de un texto escrito en el codigo del servicio:
    no es un archivo que se pueda abrir.

    calidad va de 1 a 5, y menor a 4 es parcial o dudoso. En un ingreso es la calidad anotada
    en el registro. Con MODELO=simulado es siempre 5 y no dice si el dato responde la pregunta.

    Con MODELO=simulado solo cubre tres temas: quien registra la hora de ingreso, como se validan
    la patente y el RUT, y que hacer si el modelo o la API no responden.
    En ese modo no busca en los registros de ingreso: para eso esta GET /ingresos/{patente}.
    """
    return RespuestaConsulta(**logica.responder(consulta.pregunta))


@app.get(
    "/ingresos/{patente}",
    response_model=EstadoIngreso,
    tags=["ingresos"],
    summary="Consultar el ingreso de hoy de un camion",
    responses={**NO_ENCONTRADO, **ENTRADA_INVALIDA},
)
def consultar_ingreso(
    patente: Annotated[
        str,
        Path(
            pattern=PATENTE,
            description="Patente chilena: cuatro letras y dos digitos (BXKL45) o dos letras y cuatro digitos (AB1234).",
            examples=["BXKL45"],
        ),
    ],
):
    """Busca el ingreso de hoy en el registro simulado, sin llamar al modelo."""
    ingreso = logica.ingreso_de_hoy(patente)
    if ingreso is None:
        raise HTTPException(404, f"La patente {patente.upper()} no tiene ingreso registrado hoy.")
    return EstadoIngreso(**ingreso)
