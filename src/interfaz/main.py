"""Interfaz minima del servicio de porteria (Bloque 38): una pagina para probar la API.

No tiene logica ni historial (RF-10 queda fuera de alcance): reenvia cada peticion a la API,
que encuentra en la red de Compose por el nombre del servicio, y devuelve lo que ella
contesta, incluidos sus errores. La guia viaja en el cuerpo y no en la direccion, para que
un RUT no quede en los registros.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from fastapi import Body, FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
# las consultas y extracciones llaman a Gemini, con reintentos: pueden tardar
TIMEOUT_S = 90
app = FastAPI(title="Interfaz de porteria")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Porteria</title>
<h1>Porteria</h1>

<h2>Ingreso de hoy por patente</h2>
<input id="patente" size="10" placeholder="BXKL45">
<button onclick="ingreso()">Buscar</button>

<h2>Consultar ingresos y procedimientos</h2>
<input id="q" size="50" placeholder="cuando ingreso el camion BXKL45">
<button onclick="preguntar()">Preguntar</button>

<h2>Extraer los datos de una guia</h2>
<textarea id="guia" rows="5" cols="60" placeholder="Texto de la guia de transporte"></textarea><br>
<button onclick="extraer()">Extraer</button>

<h2>Respuesta</h2>
<pre id="r"></pre>
<script>
const valor = (id) => document.getElementById(id).value;
async function mostrar(peticion) {
  const salida = document.getElementById("r");
  salida.textContent = "Esperando respuesta...";
  try {
    const r = await peticion;
    salida.textContent = JSON.stringify(await r.json(), null, 2);
  } catch (error) {
    salida.textContent = "No se pudo completar la peticion.";
  }
}
function ingreso() {
  mostrar(fetch("/ingreso?patente=" + encodeURIComponent(valor("patente"))));
}
function preguntar() {
  mostrar(fetch("/preguntar?texto=" + encodeURIComponent(valor("q"))));
}
function extraer() {
  mostrar(fetch("/extraer", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({texto: valor("guia")}),
  }));
}
</script>"""


def llamar_api(ruta, cuerpo=None):
    """GET sin cuerpo, POST con cuerpo. Devuelve el estado y el JSON que contesto la API."""
    peticion = urllib.request.Request(
        API_URL + ruta,
        data=None if cuerpo is None else json.dumps(cuerpo).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=TIMEOUT_S) as r:
            return JSONResponse(json.loads(r.read()), status_code=r.status)
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse(
            {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."},
            status_code=502,
        )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/ingreso")
def ingreso(patente: str):
    return llamar_api("/ingresos/" + urllib.parse.quote(patente.strip(), safe=""))


@app.get("/preguntar")
def preguntar(texto: str):
    return llamar_api("/consultas", {"pregunta": texto})


@app.post("/extraer")
def extraer(texto: str = Body(embed=True)):
    return llamar_api("/extracciones", {"texto": texto})
