"""Interfaz: entrega la pagina de React y reenvia /api/* a la API.

No tiene logica, ni acceso al modelo ni a la clave. Para el navegador todo es el mismo origen.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")
PAGINA = Path(__file__).resolve().parent / "web" / "dist"
TIMEOUT_S = 90  # las consultas con Gemini reintentan: pueden tardar
MAXIMO_CUERPO = 4000

app = FastAPI(title="Interfaz del portal", docs_url=None, redoc_url=None, openapi_url=None)


def llamar_api(ruta, cuerpo):
    peticion = urllib.request.Request(API_URL + ruta, data=cuerpo,
                                      headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=TIMEOUT_S) as r:
            return JSONResponse(json.loads(r.read()), status_code=r.status)
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse({"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."},
                            status_code=502)


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL, "pagina": PAGINA.is_dir()}


@app.api_route("/api/{ruta:path}", methods=["GET", "POST"])
async def reenviar(ruta: str, request: Request):
    cuerpo = await request.body() if request.method == "POST" else None
    if cuerpo is not None and len(cuerpo) > MAXIMO_CUERPO:
        return JSONResponse({"codigo": "entrada_invalida", "mensaje": "La petición es muy grande."},
                            status_code=413)
    destino = "/" + urllib.parse.quote(ruta, safe="/-_.")
    if request.url.query:
        destino += "?" + request.url.query
    return await run_in_threadpool(llamar_api, destino, cuerpo)


if PAGINA.is_dir():
    app.mount("/", StaticFiles(directory=PAGINA, html=True), name="pagina")
else:
    @app.get("/", response_class=HTMLResponse)
    def sin_pagina():
        return "<p>Falta construir la página: <code>cd interfaz/web &amp;&amp; npm ci &amp;&amp; npm run build</code></p>"
