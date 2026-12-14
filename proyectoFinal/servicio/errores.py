"""Un unico formato de error: codigo, mensaje y, si aplica, campos.

- 422 entrada_invalida: no repite el valor recibido.
- 404 / 405: con su codigo estable.
- 503: el modelo no esta disponible o falta configuracion.
- 500 error_interno: mensaje generico hacia fuera; en el log, metodo, ruta y tipo.
"""
import json

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.config import ConfiguracionIncompleta
from servicio.contratos import ContratoIncumplido
from servicio.respaldo import ModeloNoDisponible
from servicio.traza import logger

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido", 409: "conflicto"}
PROBLEMAS = {
    "missing": "falta este campo",
    "string_too_short": "es muy corto",
    "string_too_long": "es muy largo",
    "literal_error": "no es uno de los valores permitidos",
    "greater_than_equal": "es menor que lo permitido",
    "less_than_equal": "es mayor que lo permitido",
}


def error(estado, codigo, mensaje, **extra):
    return JSONResponse(status_code=estado, content={"codigo": codigo, "mensaje": mensaje, **extra})


async def entrada_invalida(request, exc):
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo",
                       "problema": PROBLEMAS.get(e["type"], "no cumple el formato")})
    return error(422, "entrada_invalida", "La petición no cumple el formato esperado.", campos=campos)


async def error_http(request, exc):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


def _registrar(evento, request, **extra):
    logger.error(json.dumps({"evento": evento, "metodo": request.method,
                             "ruta": request.url.path, **extra}, ensure_ascii=False))


async def modelo_lento(request, exc):
    _registrar("modelo_no_disponible", request)
    return error(503, "modelo_no_disponible",
                 "El modelo no responde en este momento. Reintenta en unos minutos.")


async def configuracion_incompleta(request, exc):
    _registrar("configuracion_incompleta", request)
    return error(503, "configuracion_incompleta", str(exc))


async def modelo_pedido_no_disponible(request, exc):
    _registrar("modelo_no_disponible", request, motivo=str(exc))
    return error(503, "modelo_no_disponible", f"El modelo no está disponible: {exc}.")


async def error_interno(request, exc):
    extra = {"tipo": type(exc).__name__}
    if isinstance(exc, ContratoIncumplido):
        extra["detalle"] = str(exc)
    _registrar("error_interno", request, **extra)
    return error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(TimeoutError, modelo_lento)
    app.add_exception_handler(ConfiguracionIncompleta, configuracion_incompleta)
    app.add_exception_handler(ModeloNoDisponible, modelo_pedido_no_disponible)
    app.add_exception_handler(Exception, error_interno)
