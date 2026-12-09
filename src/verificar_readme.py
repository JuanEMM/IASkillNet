"""Verifica que el README sea completo y que no mienta (Bloque 44).

Uso, desde la raiz del repositorio:
    python src/verificar_readme.py

Cambios respecto de la leccion, por este proyecto:
- El codigo esta en src/ y se revisa lo que el Dockerfile copia a la imagen.
- El README nombra tambien variables que compose.yaml fija, como API_URL: no son inventadas.
- El tipo de una variable puede ir entre parentesis o en la columna "Tipo" de la tabla.
- Los comandos pueden ser de py -3.13, python3.13 o uvicorn.
"""
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import buscar_secretos
from contar_friccion import normal, secciones

RAIZ = Path(__file__).resolve().parents[1]
README = RAIZ / "README.md"
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
MODULOS = {"pip", "pytest", "venv", "uvicorn", "http"}
# existen solo en el equipo de quien instala, no en el repositorio
PERMITIDAS = {".env", ".venv"}
CARPETAS_LOCALES = ("venv/", ".venv/")
EXTENSIONES = (".py", ".md", ".yaml", ".txt", ".png")
PYTHON = r"(?:python3?(?:\.\d+)?|py(?: -3\.\d+)?)"
LECTURA = re.compile(r"""(?:environ\.get\(|getenv\(|environ\[)["']([A-Z0-9_]+)["']""")


def leer(nombre):
    return (RAIZ / nombre).read_text(encoding="utf-8")


def cuerpo_de(texto, clave):
    for titulo, cuerpo in secciones(texto).items():
        if clave in titulo:
            return cuerpo
    return ""


def candidatos(texto):
    """Comandos del README: lineas de bloques y codigo en linea."""
    comandos = []
    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos += [linea.strip() for linea in bloque.splitlines()]
    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos += re.findall(r"`([^`\n]+)`", sin_bloques)
    return [c for c in comandos if c and not c.startswith("#")]


def secciones_presentes(texto):
    titulos = list(secciones(texto))
    faltan = [nombre for clave, nombre in SECCIONES.items()
              if not any(clave in t for t in titulos)]
    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)
    return True, f"{len(SECCIONES)} secciones presentes"


def variables_leidas():
    """Las que lee el codigo que entra en la imagen."""
    rutas = {RAIZ / r for r in re.findall(r"src/\w+\.py", leer("Dockerfile"))}
    rutas |= set((RAIZ / "src" / "servicio").glob("*.py"))
    return {n for ruta in rutas for n in LECTURA.findall(ruta.read_text(encoding="utf-8"))}


def variables(texto):
    declaradas = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", leer(".env.example"), re.M))
    fijadas = set(re.findall(r"^\s+([A-Z][A-Z0-9_]*):", leer("compose.yaml"), re.M))
    cuerpo = cuerpo_de(texto, "configuracion")
    lineas = {}
    for n in re.findall(r"`([A-Z][A-Z0-9_]{2,})`", cuerpo):
        lineas[n] = next(linea for linea in cuerpo.splitlines() if f"`{n}`" in linea)
    problemas = [f"{n} se lee en el codigo y no esta en .env.example"
                 for n in sorted(variables_leidas() - declaradas)]
    problemas += [f"{n} no esta documentada en el README"
                  for n in sorted(declaradas - set(lineas))]
    problemas += [f"{n} esta en el README y no existe"
                  for n in sorted(set(lineas) - declaradas - fijadas)]
    etiqueta = re.compile(r"\((secreto|configuracion)\)|\|\s*(secreto|configuracion)\b")
    for n in sorted(declaradas & set(lineas)):
        if not etiqueta.search(normal(lineas[n])):
            problemas.append(f"{n} no dice si es secreto o configuracion")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(declaradas)} variables, todas documentadas"


def comandos_validos(texto):
    problemas, vistos = [], 0

    def existe(ruta):
        nonlocal vistos
        vistos += 1
        if not (RAIZ / ruta).is_file():
            problemas.append(f"no existe {ruta}")

    for c in candidatos(texto):
        m = re.match(PYTHON + r" +(?:-m +([\w.]+)|(\S+\.py))", c)
        if m and m.group(1):
            vistos += 1
            if m.group(1).split(".")[0] not in MODULOS:
                problemas.append(f"modulo desconocido: {c}")
        elif m:
            existe(m.group(2))
        m = re.match(r"(?:cp|copy|Copy-Item) +(\S+) +\S+$", c)
        if m:
            existe(m.group(1))
        m = re.search(r"pip install -r +(\S+)", c)
        if m:
            existe(m.group(1))
        m = re.search(r"uvicorn +([\w.]+):\w+(?:.*--app-dir +(\S+))?", c)
        if m:
            existe(Path(m.group(2) or ".", *m.group(1).split(".")).with_suffix(".py").as_posix())
    if vistos == 0:  # sin comandos no hay nada que contradecir: no puede pasar en vacio
        return False, "el README no trae ningun comando que ejecutar"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{vistos} comandos apuntan a archivos que existen"


def rutas_validas(texto):
    problemas, vistas = [], set()
    for c in re.findall(r"`([^`\s]+)`", texto):
        if c.startswith(("/", "http") + CARPETAS_LOCALES) or c in PERMITIDAS:
            continue
        if re.search(r"[{}*<>=]", c):
            continue
        if "/" in c or c.endswith(EXTENSIONES):
            vistas.add(c)
            if not (RAIZ / c.rstrip("/")).exists():
                problemas.append(f"no existe {c}")
    if not vistas:
        return False, "el README no cita ningun archivo del proyecto"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{len(vistas)} rutas citadas, todas existen"


def puertos(texto):
    reales = set(re.findall(r'"(\d+):\d+"', leer("compose.yaml")))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    problemas = [f"el puerto {p} de compose.yaml no esta" for p in sorted(reales - citados)]
    problemas += [f"el README usa {p} y compose.yaml no" for p in sorted(citados - reales)]
    if problemas:
        return False, "; ".join(problemas)
    return True, "puertos del README: " + ", ".join(sorted(reales))


def sin_secretos(texto):
    hallazgos = []
    for n, linea in enumerate(texto.splitlines(), start=1):
        if buscar_secretos.FORMATOS.search(linea):
            hallazgos.append(f"linea {n}: clave")
        if buscar_secretos.valores_asignados(buscar_secretos.ASIGNACION, linea):
            hallazgos.append(f"linea {n}: valor de secreto")
    if hallazgos:
        return False, "; ".join(hallazgos)
    return True, "ninguna clave ni valor de secreto"


def version_de_python(texto):
    imagen = re.search(r"FROM python:(\d+\.\d+)", leer("Dockerfile")).group(1)
    citadas = re.findall(r"Python (\d+\.\d+)", texto)
    if imagen not in citadas:
        dice = ", ".join(citadas) or "ninguna"
        return False, f"la imagen usa {imagen}; el README dice {dice}"
    return True, f"el README y la imagen coinciden: Python {imagen}"


def pruebas_ejecutan(texto):
    if "python -m pytest -q" not in texto:
        return False, "el README no dice como ejecutar las pruebas"
    # sin clave: verificar el README nunca debe llamar a Gemini
    entorno = {**os.environ, "GEMINI_API_KEY": "", "MODELO": ""}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x"], cwd=RAIZ, env=entorno,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ultima = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    if r.returncode != 0:
        return False, f"pytest termina con {r.returncode}: {ultima}"
    return True, "el comando de pruebas del README termina bien"


def main():
    texto = README.read_text(encoding="utf-8")
    comprobaciones = [
        ("README-1", "secciones", secciones_presentes(texto)),
        ("README-2", "variables", variables(texto)),
        ("README-3", "comandos", comandos_validos(texto)),
        ("README-4", "rutas", rutas_validas(texto)),
        ("README-5", "puertos", puertos(texto)),
        ("README-6", "secretos", sin_secretos(texto)),
        ("README-7", "version de Python", version_de_python(texto)),
        ("README-8", "pruebas", pruebas_ejecutan(texto)),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 70, subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
