"""Busca secretos en el repositorio y en la imagen del servicio de porteria (Bloque 38).

Uso, desde la raiz del repositorio:
    python src/buscar_secretos.py
    python src/buscar_secretos.py servicio-porteria:0.3
El nombre de la imagen es opcional: sin el, SEC-5 no la revisa. Termina con codigo 0 solo si
se cumplen las cinco comprobaciones. Los valores hallados se muestran ocultos.

Es una red de seguridad: no detecta claves con otro formato ni nombres sin KEY, TOKEN,
SECRET o PASSWORD.

Cambios respecto de la leccion, por este proyecto:
- Ademas del formato AIza busca las claves AQ. de Google AI Studio y las sk-or- de OpenRouter.
- GPG_KEY no cuenta: es la huella publica que declara la imagen oficial python:3.13-slim.
- SEC-5 falla, en vez de pasar, si Docker no puede leer la imagen.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
IGNORAR = {".git", "venv", ".venv", ".venv-viejo", "__pycache__", ".pytest_cache"}
PUBLICAS = {"GPG_KEY"}

FORMATOS = re.compile(
    r"AIza[0-9A-Za-z_\-]{35}"
    r"|AQ\.[0-9A-Za-z_\-]{30,}"
    r"|sk-or-v1-[0-9a-f]{32,}"
)
NOMBRE_SECRETO = re.compile(r"KEY|TOKEN|SECRET|PASSWORD")
# Un nombre en mayusculas que contiene una de esas palabras, y un valor que parece un valor:
# ocho caracteres o mas, sin empezar como referencia ($, {, <)
NOMBRE = r"(?<![A-Za-z0-9_])([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)"
VALOR = r"([A-Za-z0-9_\-./+]{8,})"
ASIGNACION = re.compile(NOMBRE + r"[ \t]*=[ \t]*[\"']?" + VALOR)
ASIGNACION_YAML = re.compile(NOMBRE + r"[ \t]*[=:][ \t]*[\"']?" + VALOR)
# En Python el valor debe ir entre comillas, para no confundir una variable con un valor
ASIGNACION_PY = re.compile(NOMBRE + r"[ \t]*=[ \t]*[\"']" + VALOR + r"[\"']")


def ocultar(valor):
    return valor[:3] + "***"


def valores_asignados(regla, linea):
    return [m.group(2) for m in regla.finditer(linea) if m.group(1) not in PUBLICAS]


def archivos():
    """Todo el repositorio salvo carpetas ajenas y el .env, que es el lugar de los valores."""
    for carpeta, subcarpetas, nombres in os.walk(RAIZ):
        subcarpetas[:] = sorted(s for s in subcarpetas if s not in IGNORAR)
        for nombre in sorted(nombres):
            if nombre != ".env":
                yield Path(carpeta) / nombre


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        if ruta.suffix == ".py":
            regla = ASIGNACION_PY
        elif ruta.suffix in (".yml", ".yaml"):
            regla = ASIGNACION_YAML
        else:
            regla = ASIGNACION
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            lugar = f"{ruta.relative_to(RAIZ).as_posix()}:{n}"
            for m in FORMATOS.finditer(linea):
                hallazgos.append(f"{lugar} {ocultar(m.group())}")
            for valor in valores_asignados(regla, linea):
                hallazgos.append(f"{lugar} valor {ocultar(valor)}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=RAIZ)
    return r.returncode, r.stdout.strip()


def docker_salida(*args):
    try:
        r = subprocess.run(
            ["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
    except FileNotFoundError:
        return 127, ""
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    codigo, listado = git("ls-files", ".env")
    return codigo == 0 and listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = RAIZ / ".env.example"
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    consultas = (
        ("image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen),
        ("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen),
    )
    lineas = []
    for args in consultas:
        codigo, salida = docker_salida(*args)
        if codigo != 0:
            return False, f"Docker no pudo leer {imagen}: revisa que este en marcha y que exista"
        lineas += salida.splitlines()
    guardados = []
    for linea in lineas:
        guardados += valores_asignados(ASIGNACION, linea)
    if guardados:
        return False, f"{imagen} guarda {len(guardados)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
