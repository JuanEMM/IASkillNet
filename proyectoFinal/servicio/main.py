"""La capa HTTP. Sin logica de negocio: llama a logica.py e induccion.py.

Arranque, desde proyectoFinal/ (ahi estan .env y datos/):
    uvicorn servicio.main:app --reload
"""
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from servicio import almacen, config, documentos, induccion, logica, respaldo, traza
from servicio.errores import registrar
from servicio.esquemas import (
    ArticuloCompleto,
    Consulta,
    Correccion,
    DatosSeccion,
    Decision,
    ErrorRespuesta,
    Generar,
    PreguntaCompleta,
    PreguntaPractica,
    Respuesta,
    RespuestaConsulta,
    Resumen,
    Seccion,
    Trazas,
)

load_dotenv(config.RAIZ / ".env")  # solo en el equipo; las variables ya definidas mandan

app = FastAPI(
    title="Portal del trabajador",
    version="0.1.0",
    description="Responde preguntas sobre el reglamento interno, los beneficios y los bonos, con "
                "el artículo de cada dato, y arma una inducción con preguntas aprobadas por una persona.",
)
registrar(app)

INVALIDA = {422: {"model": ErrorRespuesta, "description": "Entrada invalida."}}
NO_ENCONTRADO = {404: {"model": ErrorRespuesta, "description": "No existe."}}
SIN_MODELO = {503: {"model": ErrorRespuesta, "description": "El modelo no esta disponible."}}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio",
         responses={503: {"description": "Se pidio el modelo real y no esta disponible."}})
def salud():
    """Dice si hay clave del modelo, nunca cual es, y quien atiende."""
    datos = {"entorno": config.entorno(),
             "modelo": "configurado" if config.modelo_configurado() else "sin clave"}
    try:
        activo = respaldo.elegir_modelo()
    except respaldo.ModeloNoDisponible as error:
        fallo = {"estado": "error", **datos, "modelo_activo": "ninguno", "motivo": str(error)}
        return JSONResponse(fallo, status_code=503)
    return {"estado": "ok", **datos, "modelo_activo": activo}


@app.get("/secciones", response_model=list[DatosSeccion], tags=["documentos"],
         summary="Las secciones cargadas")
def secciones():
    return logica.secciones()


@app.get("/documentos/{ident}", response_model=ArticuloCompleto, tags=["documentos"],
         summary="Leer un articulo", responses={**NO_ENCONTRADO})
def documento(ident: str):
    articulo = documentos.corpus().get(ident)
    if articulo is None:
        raise HTTPException(404, "No existe ese artículo.")
    return ArticuloCompleto(**vars(articulo))


@app.post("/consultas", response_model=RespuestaConsulta, response_model_exclude_none=True,
          tags=["consultas"], summary="Preguntar", responses={**INVALIDA, **SIN_MODELO})
def consultar(consulta: Consulta):
    """Cada item trae el id del articulo del que sale. Si los documentos no cubren la pregunta,
    items va vacia y mensaje lo explica: no es un si ni un no."""
    return RespuestaConsulta(**logica.responder(consulta.pregunta, consulta.seccion))


@app.post("/induccion/preguntas", response_model=PreguntaCompleta, status_code=201,
          tags=["induccion"], summary="Proponer una pregunta",
          responses={**INVALIDA, **SIN_MODELO,
                     409: {"model": ErrorRespuesta, "description": "La propuesta no paso la revision."}})
def proponer(pedido: Generar):
    """La pregunta queda pendiente: no la ve ningun trabajador hasta que alguien la apruebe."""
    pregunta, motivo = induccion.generar(pedido.seccion)
    if pregunta is None:
        raise HTTPException(409, f"No se propuso la pregunta: {motivo}.")
    return PreguntaCompleta(**pregunta)


@app.get("/induccion/pendientes", response_model=list[PreguntaCompleta], tags=["induccion"],
         summary="Preguntas por aprobar")
def pendientes():
    return almacen.preguntas(estado="pendiente")


@app.post("/induccion/preguntas/{ident}/decision", response_model=PreguntaCompleta,
          tags=["induccion"], summary="Aprobar o descartar", responses={**NO_ENCONTRADO, **INVALIDA})
def decidir(ident: str, decision: Decision):
    pregunta = induccion.decidir(ident, decision.aprobar)
    if pregunta is None:
        raise HTTPException(404, "No hay una pregunta pendiente con ese id.")
    return PreguntaCompleta(**pregunta)


@app.get("/induccion/practica", response_model=list[PreguntaPractica], tags=["induccion"],
         summary="Preguntas para responder")
def practica(seccion: Seccion | None = None):
    return [PreguntaPractica(**p) for p in almacen.preguntas(estado="aprobada", seccion=seccion)]


@app.post("/induccion/respuestas", response_model=Correccion, tags=["induccion"],
          summary="Responder una pregunta", responses={**NO_ENCONTRADO, **INVALIDA})
def responder(respuesta: Respuesta):
    pregunta = almacen.pregunta(respuesta.pregunta_id)
    if pregunta is None or pregunta["estado"] != "aprobada":
        raise HTTPException(404, "No existe esa pregunta.")
    acierto = respuesta.opcion == pregunta["correcta"]
    almacen.registrar_respuesta(pregunta["id"], acierto)
    traza.anotador(traza.nuevo_id())("respuesta_de_induccion", resultado="acierto" if acierto else "fallo",
                                     fuentes=[pregunta["articulo_id"]])
    return Correccion(acierto=acierto, correcta=pregunta["correcta"],
                      explicacion=pregunta["explicacion"], fuente=pregunta["articulo_id"])


@app.get("/induccion/resumen", response_model=Resumen, tags=["induccion"], summary="Resultados")
def resumen():
    return almacen.resumen()


@app.get("/trazas", response_model=Trazas, response_model_exclude_none=True, tags=["sistema"],
         summary="El flujo en vivo")
def trazas(desde: int = Query(default=0, ge=0)):
    eventos, ultimo = traza.desde(desde)
    return {"ultimo": ultimo, "eventos": eventos}
