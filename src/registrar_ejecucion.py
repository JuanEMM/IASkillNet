"""Genera docs/registro_ejecucion.md con la evidencia de una corrida (Bloque 41).

Uso, desde la raiz del repositorio, con la composicion levantada con MODELO=simulado:
    python src/registrar_ejecucion.py
El modo del modelo y de la recuperacion no se escribe a mano: se le pregunta a /salud.

Escribe solo la zona automatica (entre AUTO:INICIO y AUTO:FIN).
Lo que escribas fuera de esa zona se conserva.

Cambios respecto de la leccion, por este proyecto:
- indice_gate2/ no cuenta como cambio de codigo: el servicio real rearma el indice cada dia.
- Las pruebas anotan tambien las omitidas, y un error de pytest cuenta como falla.
"""
import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, FORMATOS

RAIZ = Path(__file__).resolve().parents[1]
REGISTRO = RAIZ / "docs" / "registro_ejecucion.md"
BITACORA = RAIZ / "docs" / "bitacora_ajustes.md"
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"
# lo que puede cambiar sin que cambie el codigo ejecutado
NO_ES_CODIGO = (":!docs/registro_ejecucion.md", ":!indice_gate2")

# Lo declaras tu. Cada pieza es "real" o "simulado" (o "respaldo").
COMPONENTES = [
    ("Interfaz web", "real", "contenedor interfaz de compose.yaml"),
    ("API", "real", "contenedor api de compose.yaml"),
    ("Registro de ingresos", "simulado", "datos_porteria.py"),
]

# segun quien atienda: (detalle de la recuperacion, detalle del modelo)
DETALLES = {
    "simulado": ("manual en memoria (servicio/cadena.py)", "ModeloSimulado, sin red ni clave"),
    "respaldo": ("manual en memoria, porque sin clave no hay embeddings",
                 "ModeloRespaldo, porque el modelo real no está disponible"),
    "real": ("índice Chroma (indice_gate2/) con embeddings de Gemini", "modelo real de Gemini"),
    "ninguno": ("ninguna disponible", "ningún modelo disponible"),
}

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    """Ejecuta un programa desde la raiz y devuelve (codigo, salida)."""
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=RAIZ)
    return r.returncode, r.stdout.strip()


def commit_del_codigo():
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0:
        return "sin repositorio git"
    _, cambios = comando("git", "status", "--porcelain", "--", ".", *NO_ES_CODIGO)
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    return f"{hash_corto} ({estado})"


def imagenes():
    _, texto = comando("docker", "compose", "ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln.startswith("{")]
    return ", ".join(sorted(f"{f['Image']} ({f['Health'] or f['State']})" for f in filas))


def pruebas():
    """Devuelve (pasan, fallan, omitidas)."""
    codigo, texto = comando(sys.executable, "-m", "pytest", "-q")

    def cuenta(patron):
        m = re.search(patron, texto)
        return int(m.group(1)) if m else 0

    pasan = cuenta(r"(\d+) passed")
    fallan = cuenta(r"(\d+) failed") + cuenta(r"(\d+) errors?\b")
    if codigo != 0 and fallan == 0:
        fallan = 1  # pytest termino mal sin decir cuantas: no se anota como exito
    return pasan, fallan, cuenta(r"(\d+) skipped")


def iteraciones():
    if not BITACORA.exists():
        return 0, 0
    filas = [ln for ln in BITACORA.read_text(encoding="utf-8").splitlines()
             if ln.startswith("| ") and ln[2].isdigit()]
    conservadas = sum(1 for ln in filas if "| conservar |" in ln)
    return len(filas), conservadas


def modelo_activo():
    """Pregunta a la API que modelo atiende: no lo declara el script."""
    try:
        datos = httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modelo_activo", "desconocido")


def componentes():
    modo = modelo_activo()
    recuperacion, modelo = DETALLES.get(modo, ("no se pudo consultar", "no se pudo consultar"))
    return COMPONENTES + [("Recuperación", modo, recuperacion), ("Modelo", modo, modelo)]


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan, omitidas = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)
    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in componentes()]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan, {omitidas} omitidas.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas (ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "; ".join(r["motivos"])
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    return bool(FORMATOS.search(texto) or ASIGNACION.search(texto))


def armar(zona, previo):
    """Reemplaza solo lo que hay entre las marcas; lo de antes y lo de despues se conserva."""
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"


def main():
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)
    except httpx2.HTTPError:
        print("La solución no responde: ejecuta docker compose up -d")
        return 1
    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO.relative_to(RAIZ).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
