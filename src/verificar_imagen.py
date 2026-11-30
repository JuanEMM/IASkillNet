"""Ejecuta la imagen del servicio de porteria y comprueba su comportamiento (Bloque 37).

Uso, desde la raiz del repositorio y con Docker en marcha:
    python src/verificar_imagen.py
    python src/verificar_imagen.py servicio-porteria:0.1
Arranca un contenedor en el puerto 8099, hace seis comprobaciones y lo elimina siempre al terminar.

Cambios respecto de la leccion, por el servicio de porteria:
- El contenedor arranca con indice_gate2/ montado como volumen, como dice la ficha (seccion 3).
- La clave entra al arrancar con --env-file .env, nunca en la imagen. Sin .env (o sin
  GEMINI_API_KEY) se omiten los casos con "modelo": True, igual que en tests/test_api.py.
- Cada caso espera hasta 60 s: las consultas llaman a Gemini (RNF-02 admite hasta 60 s).
- IMG-4 revisa /app y /app/src, porque el codigo vive en src/.
"""
import subprocess
import sys
import time
from pathlib import Path

import httpx2
from dotenv import dotenv_values

from casos import CASOS, ejecutar_caso

RAIZ = Path(__file__).resolve().parents[1]
ENV = RAIZ / ".env"
INDICE = RAIZ / "indice_gate2"
IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "servicio-porteria:0.2"
NOMBRE = "verificacion-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"
TIMEOUT_S = 60
HAY_CLAVE = ENV.exists() and bool(dotenv_values(ENV).get("GEMINI_API_KEY"))


def docker(*args):
    r = subprocess.run(
        ["docker", *args], capture_output=True, text=True
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def arrancar():
    publicar = f"{PUERTO}:8000"
    indice = f"type=bind,src={INDICE},dst=/app/indice_gate2"
    clave = ["--env-file", str(ENV)] if HAY_CLAVE else []
    docker("run", "-d", "--name", NOMBRE, "-p", publicar,
           "--mount", indice, *clave, IMAGEN)


def esperar(url, segundos=30):
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            if httpx2.get(url, timeout=2).status_code == 200:
                return True
        except httpx2.HTTPError:
            pass
        time.sleep(0.5)
    return False


def existe_imagen():
    codigo, _ = docker("image", "inspect", IMAGEN)
    if codigo != 0:
        return False, f"no existe la imagen {IMAGEN}"
    return True, f"imagen {IMAGEN}"


def responde_salud():
    esperado = esperar(BASE + "/salud")
    return esperado, f"GET /salud en el puerto {PUERTO}"


def usuario_comun():
    _, uid = docker("exec", NOMBRE, "id", "-u")
    return uid != "0", f"uid del proceso: {uid}"


def sin_claves():
    _, listado = docker("exec", NOMBRE, "ls", "-a", "/app")
    _, listado_src = docker("exec", NOMBRE, "ls", "-a", "/app/src")
    archivos = listado.split()
    todos = archivos + listado_src.split()
    ok = ".env" not in todos and ".git" not in todos
    return ok, f"contenido de /app: {archivos}"


def casos_pasan():
    casos = [c for c in CASOS if HAY_CLAVE or not c.get("modelo")]
    with httpx2.Client(base_url=BASE, timeout=TIMEOUT_S) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in casos]
    bien = sum(1 for ok, _, _ in resultados if ok)
    omitidos = len(CASOS) - len(casos)
    nota = f" ({omitidos} con modelo omitidos: falta GEMINI_API_KEY en .env)" if omitidos else ""
    return bien == len(casos), f"{bien} de {len(casos)} casos{nota}"


def con_salud():
    plantilla = (
        "{{if .State.Health}}{{.State.Health.Status}}"
        "{{else}}sin healthcheck{{end}}"
    )
    for _ in range(20):
        _, estado = docker("inspect", "-f", plantilla, NOMBRE)
        if estado in ("healthy", "sin healthcheck"):
            break
        time.sleep(1)
    return estado == "healthy", f"estado de salud: {estado}"


COMPROBACIONES = [
    ("IMG-1", "la imagen existe", existe_imagen),
    ("IMG-2", "el contenedor responde en /salud", responde_salud),
    ("IMG-3", "no corre como administrador", usuario_comun),
    ("IMG-4", "sin claves ni git dentro", sin_claves),
    ("IMG-5", "la tabla de casos pasa", casos_pasan),
    ("IMG-6", "el contenedor se declara sano", con_salud),
]


def ejecutar():
    cumplidas = 0
    try:
        docker("rm", "-f", NOMBRE)
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            if i == 1:
                arrancar()
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i == 0 and not ok:
                break
    finally:
        docker("rm", "-f", NOMBRE)
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
