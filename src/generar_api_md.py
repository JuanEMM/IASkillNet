"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion (Bloque 45).

Uso, desde la raiz del repositorio:
    python src/generar_api_md.py              # escribe docs/api.md
    python src/generar_api_md.py --comprobar  # falla si no esta al dia

No usa la clave del modelo aunque exista un .env: nunca llama a Gemini.
"""
import contextlib
import json
import logging
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from datos_porteria import INGRESOS_EJEMPLO
from ejecutar_matriz import ExtractorSimulado
from ejemplos_api import EJEMPLOS
from servicio import logica
from servicio.main import app

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "docs" / "api.md"
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
# todo ejemplo parte de aqui, tenga lo que tenga el equipo o el .env
ENTORNO_BASE = {"GEMINI_API_KEY": "", "MODELO": "simulado",
                "PERMITIR_RESPALDO": "0", "ENTORNO": "desarrollo"}
# valores que cambian en cada peticion: sin fijarlos, --comprobar fallaria siempre
CAMBIANTES = {"trace_id": "<id de la peticion>", "dateInput": "<fecha y hora de la extraccion>"}
# lo que el contrato no declara y quien usa /salud necesita
SALUD_CAMPOS = {
    "estado": "ok si el servicio puede arrancar con lo pedido; error si se pidio el modelo real y no esta.",
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY; sin clave si no.",
    "modelo_activo": "Quien atiende las consultas: real, simulado, respaldo o ninguno. Con ninguno, "
                     "las consultas responden 503.",
    "motivo": "Solo con estado error: por que no hay modelo.",
}


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    os.environ.update(entorno)
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


@contextlib.contextmanager
def sin_clientes_reales():
    """Aparta los clientes de Gemini ya creados y calla los registros mientras se generan ejemplos."""
    antes = (logica._rag, logica._extractor, logica.logger.disabled)
    logica._rag, logica._extractor, logica.logger.disabled = None, None, True
    registro_http = logging.getLogger("httpx2")
    nivel = registro_http.level
    registro_http.setLevel(logging.WARNING)
    try:
        yield
    finally:
        logica._rag, logica._extractor, logica.logger.disabled = antes
        registro_http.setLevel(nivel)


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{celda(esquema['pattern'])}`")
    return ", ".join(partes) or "sin restriccion"


def celda(texto):
    """Una barra vertical dentro de una celda partiria la tabla."""
    return texto.replace("|", "\\|")


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    if "json" not in ej:
        return f"curl -s {BASE}{ej['ruta']}"
    cuerpo = json.dumps(ej["json"], ensure_ascii=False)
    return (f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'")


def python_de(ej):
    """El mismo ejemplo en una linea, que no depende de como la terminal trate las comillas.

    Con Gemini una respuesta puede tardar mas que los 5 segundos que httpx2 espera por omision.
    """
    url = f"{BASE}{ej['ruta']}"
    llamada = (f"httpx2.post('{url}', json={ej['json']!r}, timeout=60)" if "json" in ej
               else f"httpx2.get('{url}')")
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


def condicion(ej):
    """Frase que dice como arrancar el servicio para obtener ese ejemplo."""
    modelo = ej.get("entorno", {}).get("MODELO")
    if ej.get("doble"):
        return ("Se genero con un doble en lugar de Gemini: muestra la forma de la respuesta y la "
                "validacion por codigo, no lo que extrae el modelo real. En el servicio hace falta la clave.")
    if modelo == "real":
        return "Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`."
    if modelo == "":
        return "Se obtiene arrancando el servicio sin `GEMINI_API_KEY` y con `MODELO` vacio."
    if ej["ruta"] == "/extracciones" and "json" in ej and len(ej["json"]["texto"]) >= 20:
        return "Se obtiene arrancando el servicio sin `GEMINI_API_KEY`, aun con `MODELO=simulado`."
    return None


def estable(cuerpo):
    return {k: CAMBIANTES.get(k, v) for k, v in cuerpo.items()}


def ejecutar(cliente, ej):
    with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        logica._extractor = (ExtractorSimulado(), "") if ej.get("doble") else None
        try:
            r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
        finally:
            logica._extractor = None
    return r.status_code, estable(r.json())


def ruta_de(ejemplo_ruta):
    """/ingresos/BXKL45 se documenta bajo /ingresos/{patente}."""
    if ejemplo_ruta.startswith("/ingresos/"):
        return "/ingresos/{patente}"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    if condicion(ej):
        lineas += [condicion(ej), ""]
    return lineas + [
        "```", curl(ej), "```", "",
        "En Windows PowerShell, o si prefieres Python:", "",
        "```", python_de(ej), "```", "",
        f"Respuesta: estado **{estado}**.", "",
        "```json", json.dumps(cuerpo, ensure_ascii=False, indent=2), "```", "",
    ]


def datos_extra(ruta):
    """Tablas que el contrato no tiene: salen de los datos del servicio, no de otra lista."""
    if ruta == "/salud":
        filas = [f"| `{nombre}` | {texto} |" for nombre, texto in SALUD_CAMPOS.items()]
        return ["**Campos de la respuesta**", "", "| Campo | Significado |",
                "|-------|-------------|", *filas, ""]
    if ruta == "/ingresos/{patente}":
        hoy = sorted({fila[2] for fila in INGRESOS_EJEMPLO if fila[0] == 0})
        return ["**Patentes con ingreso hoy (datos simulados)**", "",
                ", ".join(f"`{p}`" for p in hoy) + ". Cualquier otra patente valida da 404.", ""]
    return []


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    if op.get("parameters"):
        lineas += ["**Parametro de ruta**", "", "| Nombre | Regla | Descripcion |",
                   "|--------|-------|-------------|"]
        lineas += [f"| `{p['name']}` | {regla(p['schema'])} | {celda(p.get('description', ''))} |"
                   for p in op["parameters"]]
        lineas.append("")
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        lineas += ["**Cuerpo (JSON)**", "", "| Campo | Regla | Descripcion |",
                   "|-------|-------|-------------|"]
        lineas += [f"| `{nombre}` | {regla(e)} | {celda(e['description'])} |"
                   for nombre, e in esquema_de(spec, ref)["properties"].items()]
        lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "|--------|-------------|"]
    for codigo, r in op["responses"].items():
        lineas.append(f"| {codigo} | {CORRECTA if codigo == '200' else celda(r['description'])} |")
    lineas += ["", "**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = ["## Formato de los errores", "", "Todos los errores tienen la misma forma:", "",
              "| Campo | Descripcion |", "|-------|-------------|"]
    lineas += [f"| `{nombre}` | {celda(e['description'])} |" for nombre, e in campos["properties"].items()]
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [f"{metodo.upper()} {ruta}"
            for ruta, metodos in spec["paths"].items()
            for metodo in metodos
            if (metodo.upper(), ruta) not in cubiertas]


def documento():
    spec = app.openapi()
    lineas = [
        "# Referencia de la API", "",
        "Generado por `src/generar_api_md.py`: cada respuesta es la que el servicio devuelve. "
        "No se edita a mano.", "",
        f"Direccion base: {BASE}", "",
        "Salvo que un ejemplo diga otra cosa, se obtiene sin clave y con `MODELO=simulado`. "
        "Los valores entre `<` y `>` cambian en cada peticion.", "",
        "La linea de Python imprime un diccionario de Python: se lee `None`, `True` y `False` "
        "donde el JSON dice `null`, `true` y `false`.", "",
    ]
    with sin_clientes_reales():
        cliente = TestClient(app, raise_server_exceptions=False)
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    nombre = SALIDA.relative_to(RAIZ).as_posix() if SALIDA.is_relative_to(RAIZ) else SALIDA.name
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.is_file() else None
        if actual != texto:
            print(f"{nombre} esta desactualizado: ejecuta python src/generar_api_md.py")
            return 1
        print(f"{nombre} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {nombre}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
