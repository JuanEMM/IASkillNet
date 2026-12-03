"""Verifica la composicion del servicio de porteria (Bloque 38).

Uso, desde la raiz del repositorio, con Docker en marcha y los puertos 8000 y 8080 libres:
    python src/verificar_stack.py
Levanta la composicion, hace siete comprobaciones y siempre la apaga al terminar.

Cambios respecto de la leccion, por el servicio de porteria:
- STK-5 pide por la interfaz el ingreso de hoy de BXKL45, que llega hasta la API sin llamar a
  Gemini: la composicion se puede verificar en un clon sin clave.
- STK-6 omite los casos con "modelo": True si /salud informa "sin clave".
- Cada caso espera hasta 60 s: las consultas llaman a Gemini (RNF-02 admite hasta 60 s).
"""
import json
import subprocess
import sys
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso

RAIZ = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
PATENTE = "BXKL45"
TIMEOUT_S = 60


def compose(*args):
    r = subprocess.run(
        ["docker", "compose", *args], capture_output=True, text=True,
        encoding="utf-8", errors="replace", cwd=RAIZ,
    )
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, _, error = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(error)
    return True, "compose.yaml es valido"


def arranca():
    codigo, _, error = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    if codigo != 0:
        return False, ultima_linea(error)
    return True, "docker compose up --wait termino sin errores"


def servicios_sanos():
    _, salida, _ = compose("ps", "--format", "json")
    # segun la version, Compose entrega una lista JSON o un objeto por linea
    if salida.startswith("["):
        filas = json.loads(salida)
    else:
        filas = [json.loads(ln) for ln in salida.splitlines() if ln]
    estados = {f["Service"]: f["Health"] or f["State"] for f in filas}
    ok = bool(estados) and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    r = httpx2.get(API + "/salud", timeout=5)
    return r.status_code == 200, f"GET {API}/salud -> {r.json()}"


def interfaz_llega_a_api():
    r = httpx2.get(INTERFAZ + "/ingreso", params={"patente": PATENTE}, timeout=10)
    ok = r.status_code == 200 and "fuente" in r.json()
    return ok, f"estado {r.status_code}: {r.text[:60]}"


def casos_pasan():
    hay_clave = httpx2.get(API + "/salud", timeout=5).json().get("modelo") == "configurado"
    casos = [c for c in CASOS if hay_clave or not c.get("modelo")]
    with httpx2.Client(base_url=API, timeout=TIMEOUT_S) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in casos]
    bien = sum(1 for ok, _, _ in resultados if ok)
    fallan = [c["id"] for c, (ok, _, _) in zip(casos, resultados) if not ok]
    omitidos = len(CASOS) - len(casos)
    nota = f" ({omitidos} con modelo omitidos: el servicio informa 'sin clave')" if omitidos else ""
    detalle = f"; fallan {fallan}" if fallan else ""
    return not fallan, f"{bien} de {len(casos)} casos en la API{nota}{detalle}"


def baja_limpia():
    codigo, _, _ = compose("down")
    _, restantes, _ = compose("ps", "-a", "-q")
    return codigo == 0 and restantes == "", "no queda ningun contenedor del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i <= 1 and not ok:
                break
    finally:
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
