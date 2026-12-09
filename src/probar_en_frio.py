"""Sigue el README al pie de la letra sobre un clon limpio (Bloque 44).

Uso, desde la raiz del repositorio, con todo guardado en git (solo lo que esta en un commit
llega al clon):
    python src/probar_en_frio.py

Cambios respecto de la leccion, por este proyecto:
- El README trae un bloque de instalacion por sistema: se sigue el del equipo.
- Sin clave, las consultas necesitan MODELO=simulado en .env, como dice el README.
- Ninguna variable del equipo llega al clon: no se llama a Gemini.
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

from verificar_readme import RAIZ, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO = 8000
PREGUNTA = "Quien registra la hora de ingreso?"
FUENTE = "procedimiento_ingreso.md"
DEL_EQUIPO = ("PYTHONPATH", "VIRTUAL_ENV", "GEMINI_API_KEY", "MODELO", "PERMITIR_RESPALDO", "ENTORNO")


def lineas_de_codigo(texto, clave, contiene=None):
    """Lineas del primer bloque de la seccion `clave` que contenga `contiene`."""
    for bloque in cuerpo_de(texto, clave).split("```")[1::2]:
        lineas = [linea.strip() for linea in bloque.splitlines()[1:]]
        lineas = [linea for linea in lineas if linea and not linea.startswith("#")]
        if contiene is None or any(contiene in linea for linea in lineas):
            return lineas
    return []


def es_activacion(orden):
    """Activar el entorno no sirve entre procesos: aqui se hace poniendolo primero en el PATH."""
    return orden.startswith("source ") or "\\Scripts\\" in orden


def ejecutar(orden, carpeta, entorno):
    r = subprocess.run(orden, shell=True, cwd=carpeta, env=entorno, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    salida = [linea for linea in (r.stdout + r.stderr).splitlines()
              if linea.strip() and not linea.startswith("[notice]")]
    return r.returncode, (salida[-1][:110] if salida else "")


def detener(proceso):
    """Cierra el servicio y todo lo que arranco para dejarlo en marcha."""
    if WINDOWS:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proceso.pid)], capture_output=True)
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(f"http://127.0.0.1:{PUERTO}{ruta}", data=datos,
                                      headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=10) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as error:  # respondio, aunque con un error
        return error.code, json.load(error)


def esperar_salud():
    for _ in range(60):
        try:
            return pedir("/salud")
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append(ok)
    marca = "PASA " if ok else "FALLA"
    print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 70,
                        subsequent_indent="      "), flush=True)
    return ok


def preparar_env(clon, texto):
    """La configuracion que pide el README: copiar el ejemplo y, sin clave, MODELO=simulado."""
    env = (clon / ".env.example").read_text(encoding="utf-8")
    if "MODELO=simulado" in cuerpo_de(texto, "arrancar"):
        env = re.sub(r"^MODELO=.*$", "MODELO=simulado", env, flags=re.M)
    (clon / ".env").write_text(env, encoding="utf-8")


def recorrido(resultados):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        r = subprocess.run(["git", "clone", "--quiet", str(RAIZ), str(clon)], capture_output=True)
        archivos = []
        if r.returncode == 0:
            archivos = subprocess.run(["git", "ls-files"], cwd=clon, capture_output=True,
                                      text=True, encoding="utf-8", errors="replace").stdout.split("\n")
        if not paso(resultados, "FRIO-1", "clon limpio", bool(archivos),
                    f"{len(archivos) - 1 if archivos else 0} archivos llegan desde git"):
            return
        texto = (clon / "README.md").read_text(encoding="utf-8")

        pasos = [orden for orden in lineas_de_codigo(texto, "instalacion",
                                                     "Scripts" if WINDOWS else "source")
                 if not es_activacion(orden)]
        if not pasos:
            paso(resultados, "FRIO-2", "instalacion", False,
                 "el README no trae comandos de instalacion para este sistema")
            return
        nombre = re.search(r"-m venv +(\S+)", " ".join(pasos))
        carpeta = clon / (nombre.group(1) if nombre else "venv") / ("Scripts" if WINDOWS else "bin")
        entorno = {k: v for k, v in os.environ.items() if k.upper() not in DEL_EQUIPO + ("PATH",)}
        entorno["PATH"] = f"{carpeta}{os.pathsep}{os.environ['PATH']}"
        entorno["PYTHONUTF8"] = "1"
        for orden in pasos:
            codigo, ultima = ejecutar(orden, clon, entorno)
            if codigo != 0:
                paso(resultados, "FRIO-2", "instalacion", False,
                     f"{orden!r} termina con {codigo}: {ultima}")
                return
        paso(resultados, "FRIO-2", "instalacion", True,
             f"{len(pasos)} comandos del README terminaron bien")

        pruebas = lineas_de_codigo(texto, "pruebas", "pytest")
        if not pruebas:
            paso(resultados, "FRIO-3", "pruebas", False, "el README no dice como probar")
            return
        codigo, ultima = ejecutar(pruebas[0], clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)

        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(resultados, "FRIO-4", "arranque", False, "el README no dice como arrancar sin Docker")
            return
        if not puerto_libre():
            paso(resultados, "FRIO-4", "arranque", False,
                 f"el puerto {PUERTO} esta ocupado; deten lo que lo usa")
            return
        preparar_env(clon, texto)
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(orden, shell=True, cwd=clon, env=entorno,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            salud = esperar_salud()
            arriba = salud is not None and salud[0] == 200
            if not paso(resultados, "FRIO-4", "arranque", arriba,
                        f"/salud responde {salud[1]}" if salud else
                        "el servicio no respondio en 30 segundos"):
                return
            estado, cuerpo = pedir("/consultas", {"pregunta": PREGUNTA})
            ok = estado == 200 and FUENTE in cuerpo.get("fuentes", [])
            paso(resultados, "FRIO-5", "consulta", ok,
                 f"fuentes: {cuerpo.get('fuentes')}" if estado == 200 else f"{estado} {cuerpo}")
        finally:
            detener(servidor)


def main():
    resultados = []
    recorrido(resultados)
    print(f"\n{sum(resultados)} de {len(resultados)} pasos cumplidos")
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
