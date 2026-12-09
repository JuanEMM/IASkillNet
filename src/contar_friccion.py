"""Cuenta las fricciones del diario por seccion del README (Bloque 44).

Uso, desde la raiz del repositorio:
    python src/contar_friccion.py
    python src/contar_friccion.py --readme README.md
Con --readme comprueba que el README tenga cada seccion que el diario pide.
"""
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DIARIO = Path(__file__).resolve().parents[1] / "docs" / "diario_de_friccion.md"


def normal(texto):
    base = unicodedata.normalize("NFKD", texto).casefold()
    return "".join(c for c in base if not unicodedata.combining(c))


def secciones(texto):
    """Devuelve {titulo normalizado: cuerpo}. Un "#" dentro de un bloque de codigo no es titulo."""
    resultado, titulo, en_bloque = {}, None, False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            en_bloque = not en_bloque
        encabezado = None if en_bloque else re.match(r"#{1,3} +(.+)$", linea)
        if encabezado:
            titulo = normal(encabezado.group(1))
            resultado[titulo] = ""
        elif titulo is not None:
            resultado[titulo] += linea + "\n"
    return resultado


def leer_diario(ruta=DIARIO):
    """Devuelve la seccion de cada fila numerada de la tabla."""
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        celdas = [c.strip() for c in linea.strip("|").split("|")]
        if len(celdas) == 4 and celdas[0].isdigit():
            filas.append(celdas[3])
    return filas


def falta_en(readme, seccion):
    partes = secciones(readme.read_text(encoding="utf-8"))
    if normal(seccion) == "descripcion":  # no lleva titulo propio: va bajo el titulo principal
        primero = next(iter(partes.values()), "")
        return len([linea for linea in primero.splitlines() if linea.strip()]) < 3
    return not any(normal(seccion) in titulo for titulo in partes)


def main(argumentos):
    filas = leer_diario()
    cuentas = Counter(filas)
    for seccion, n in sorted(cuentas.items(), key=lambda x: (-x[1], x[0])):
        print(f"{seccion:<22}{n}")
    print(f"\n{len(filas)} fricciones en {len(cuentas)} secciones")
    if "--readme" not in argumentos:
        return 0
    readme = Path(argumentos[argumentos.index("--readme") + 1])
    faltan = [s for s in cuentas if falta_en(readme, s)]
    for seccion in faltan:
        print(f"FALTA la seccion {seccion}")
    if faltan:
        return 1
    print(f"{readme.name} tiene las {len(cuentas)} secciones del diario")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
