"""Carga los documentos de las tres secciones y los parte en fragmentos citables.

Formato de cada archivo:
    # Nombre de la seccion
    > ficticio: si                      (opcional: la informacion es inventada)
    ## Capitulo
    ### Articulo 12. Titulo             (o "### Titulo" si no es un articulo)
    texto

datos/reglamento.md es el reglamento del proyecto, con los datos de empresa y personas
cambiados por ficticios. datos/ejemplo/reglamento.md es uno corto, inventado, para las pruebas
(SOLO_EJEMPLO=1). datos/privado/<seccion>.md, si existe, reemplaza a los anteriores: ahi va un
documento propio, que no se sube a git.
"""
import re
from dataclasses import dataclass
from functools import lru_cache

from servicio import config

DATOS = config.RAIZ / "datos"
SECCIONES = {"reglamento": "Reglamento interno", "beneficios": "Beneficios", "bonos": "Bonos"}
PREFIJOS = {"reglamento": "reg", "beneficios": "ben", "bonos": "bon"}
MAX_FRAGMENTO = 1200
ARTICULO = re.compile(r"^(Art[ií]culo\s+(\d+)(\s+bis)?)\b[.:]?\s*(.*)$", re.I)


@dataclass(frozen=True)
class Articulo:
    id: str
    seccion: str
    capitulo: str
    referencia: str
    titulo: str
    texto: str
    ficticio: bool


def ruta_de(seccion):
    privada = DATOS / "privado" / f"{seccion}.md"
    if privada.is_file() and not config.solo_ejemplo():
        return privada
    if seccion == "reglamento" and config.solo_ejemplo():
        return DATOS / "ejemplo" / "reglamento.md"
    return DATOS / f"{seccion}.md"


def leer(seccion, ruta=None):
    """Devuelve la lista de articulos de una seccion, en el orden del documento."""
    contenido = (ruta or ruta_de(seccion)).read_text(encoding="utf-8")
    ficticio = bool(re.search(r"^> *ficticio: *si", contenido, re.M | re.I))
    bloques, capitulo, actual = [], "", None
    for linea in contenido.splitlines():
        if linea.startswith("### "):
            actual = {"encabezado": linea[4:].strip(), "capitulo": capitulo, "lineas": []}
            bloques.append(actual)
        elif linea.startswith("## "):
            capitulo, actual = linea[3:].strip(), None
        elif actual is not None:
            actual["lineas"].append(linea)

    articulos, usados = [], set()
    for n, bloque in enumerate(bloques, start=1):
        m = ARTICULO.match(bloque["encabezado"])
        if m:
            referencia = f"Artículo {m.group(2)}" + (" bis" if m.group(3) else "")
            # sin titulo propio vale el nombre del capitulo, sin la parte ni el numero
            titulo = m.group(4).strip() or bloque["capitulo"].split(" · ")[-1]
            clave = m.group(2) + ("bis" if m.group(3) else "")
        elif anexo := re.match(r"^(Anexo (\d+))\.?\s*(.*)$", bloque["encabezado"]):
            referencia, titulo = anexo.group(1), anexo.group(3).strip() or bloque["capitulo"]
            clave = f"anexo{anexo.group(2)}"
        else:
            referencia = titulo = bloque["encabezado"]
            # en el reglamento un numero suelto chocaria con el de un articulo
            clave = f"x{n}" if seccion == "reglamento" else str(n)
        ident = f"{PREFIJOS[seccion]}-{clave}"
        if ident in usados:
            ident = f"{PREFIJOS[seccion]}-x{n}"
        usados.add(ident)
        texto = "\n".join(bloque["lineas"]).strip()
        if texto:
            articulos.append(Articulo(ident, seccion, bloque["capitulo"], referencia, titulo,
                                      texto, ficticio))
    return articulos


def fragmentar(texto, maximo=MAX_FRAGMENTO):
    """Parte un texto largo respetando parrafos y, si no alcanza, oraciones."""
    piezas = []
    for parrafo in (p.strip() for p in re.split(r"\n+", texto)):
        while len(parrafo) > maximo:
            corte = parrafo.rfind(". ", 0, maximo)
            corte = corte + 1 if corte > maximo // 3 else maximo
            piezas.append(parrafo[:corte].strip())
            parrafo = parrafo[corte:].strip()
        if parrafo:
            piezas.append(parrafo)
    bloques, actual = [], ""
    for pieza in piezas:
        if actual and len(actual) + len(pieza) + 1 > maximo:
            bloques.append(actual)
            actual = pieza
        else:
            actual = f"{actual}\n{pieza}" if actual else pieza
    if actual:
        bloques.append(actual)
    return bloques


@lru_cache(maxsize=1)
def corpus():
    """{id: Articulo} de las tres secciones."""
    return {a.id: a for seccion in SECCIONES for a in leer(seccion)}


@lru_cache(maxsize=1)
def fragmentos():
    """Lo que se indexa: cada fragmento sabe de que articulo y seccion es."""
    salida = []
    for a in corpus().values():
        for i, trozo in enumerate(fragmentar(a.texto), start=1):
            salida.append({"id": f"{a.id}#{i}", "fuente": a.id, "seccion": a.seccion,
                           "titulo": f"{a.referencia} {a.titulo}", "texto": trozo,
                           "encabezado": f"{a.referencia} ({a.titulo})"})
    return salida


def olvidar_cache():
    corpus.cache_clear()
    fragmentos.cache_clear()
