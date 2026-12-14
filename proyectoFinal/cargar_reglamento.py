"""Convierte el PDF del reglamento en datos/privado/reglamento.md, ordenado por capitulo y articulo.

Uso, desde proyectoFinal/:
    python cargar_reglamento.py "ruta/al/Reglamento.pdf"

Necesita pdftotext (viene con Git para Windows). Entran el titulo preliminar, los articulos y los
anexos 1 a 3. Quedan fuera la portada, el indice, el registro de cargos y los formularios.
El resultado no se sube a git (ver .gitignore).
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "datos" / "privado" / "reglamento.md"
CANDIDATOS = [r"C:\Program Files\Git\mingw64\bin\pdftotext.exe",
              r"C:\Program Files (x86)\Git\mingw32\bin\pdftotext.exe",
              r"C:\Program Files\Git\mingw32\bin\pdftotext.exe"]

ARTICULO = re.compile(r"^ART[IÍ]CULO\s+(?:N[°º]\s*)?(\d+)\s*[°º]?\s*(BIS)?\s*[°º]?\s*[.:\-]*\s*(.*)$")
CAPITULO = re.compile(r"^CAP[IÍ]TULO\s+([IVXLC]+)\s*[.:\-]*\s*(.*)$")
PARTE = re.compile(r"^(PRIMERA|SEGUNDA|TERCERA) PARTE\b")
ANEXO = re.compile(r"^ANEXO\s+N[°º]\s*([123])\s*[.:\-]*\s*(.*)$")
FIN = re.compile(r"^Anexo\s+4\s*:|^ANEXO\s+N[°º]\s*4\b", re.I)
VINETA = re.compile(r"^(?:\d{1,2}[).]|[a-zñ]\)|[IVX]+\.-|[•\-–·❖➢])\s*")


def texto_del_pdf(pdf):
    programa = shutil.which("pdftotext") or next((c for c in CANDIDATOS if Path(c).is_file()), None)
    if programa is None:
        raise SystemExit("No se encontro pdftotext: instala Git para Windows o Poppler.")
    with tempfile.TemporaryDirectory() as carpeta:
        destino = Path(carpeta) / "texto.txt"
        subprocess.run([programa, "-enc", "UTF-8", "-layout", str(pdf), str(destino)], check=True)
        return destino.read_text(encoding="utf-8", errors="replace")


def lineas_utiles(texto):
    """Desde el titulo preliminar: la portada y el indice quedan fuera. Sin numeros de pagina."""
    paginas = texto.split("\f")
    primera = next((i for i, p in enumerate(paginas)
                    if re.search(r"^\s*ART[IÍ]CULO\s+1\s*[°º]?\s*$", p, re.M)), None)
    if primera is None:
        raise SystemExit("No se encontro el 'ARTICULO 1' en el PDF: revisa que sea el reglamento.")
    lineas = []
    for pagina in paginas[max(primera - 1, 0):]:
        propias = pagina.splitlines()
        while propias and (not propias[-1].strip() or re.fullmatch(r"\s*\d{1,3}\s*", propias[-1])):
            propias.pop()
        lineas += [" ".join(l.split()) for l in propias]
    return lineas


def parrafos(lineas):
    """Une las lineas cortadas por el ancho de pagina; una vineta o una linea vacia separan."""
    salida, actual = [], ""
    for linea in lineas:
        if not linea or VINETA.match(linea):
            # una linea vacia a mitad de oracion no corta el parrafo
            if actual and (linea or actual.endswith((".", ":", ";"))):
                salida.append(actual)
                actual = ""
            if linea:
                actual = linea
        else:
            actual = f"{actual} {linea}" if actual else linea
    if actual:
        salida.append(actual)
    return salida


def organizar(lineas):
    """Devuelve [(capitulo, encabezado, [lineas])] en orden."""
    bloques = [["Título preliminar", "Título preliminar", []]]
    parte, capitulo, ultimo, en_anexos = "", "Título preliminar", 0, False
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if en_anexos and FIN.match(linea):
            break
        m_parte, m_cap = PARTE.match(linea), CAPITULO.match(linea)
        m_art, m_anexo = ARTICULO.match(linea), ANEXO.match(linea)
        if m_parte:
            parte = f"{m_parte.group(1).capitalize()} parte"
        elif m_cap and not en_anexos:
            titulo = m_cap.group(2)
            # el titulo en mayusculas puede seguir en la linea siguiente
            siguiente = next((l for l in lineas[i + 1:i + 3] if l), "")
            if siguiente and siguiente == siguiente.upper() and not ARTICULO.match(siguiente):
                titulo = f"{titulo} {siguiente}".strip()
                lineas[lineas.index(siguiente, i + 1)] = ""
            capitulo = " · ".join(x for x in (parte, f"Capítulo {m_cap.group(1)}",
                                              titulo.capitalize()) if x)
        elif m_art and not en_anexos and (
                ultimo < int(m_art.group(1)) <= ultimo + 6
                or (m_art.group(2) and int(m_art.group(1)) == ultimo)):
            ultimo = int(m_art.group(1))
            nombre = f"Artículo {ultimo}" + (" bis" if m_art.group(2) else "")
            resto = m_art.group(3).strip(" .:-")
            # lo que sigue al numero es un titulo solo si es corto y en mayusculas
            es_titulo = resto and len(resto) < 90 and resto == resto.upper()
            encabezado = f"{nombre}. {resto.capitalize()}" if es_titulo else nombre
            bloques.append([capitulo, encabezado, [] if es_titulo or not resto else [resto]])
        elif m_anexo and ultimo > 200:
            en_anexos = True
            capitulo = "Anexos"
            titulo = m_anexo.group(2).strip().capitalize()
            bloques.append([capitulo, f"Anexo {m_anexo.group(1)}. {titulo}", []])
        else:
            bloques[-1][2].append(linea)
        i += 1
    return bloques


def a_markdown(bloques):
    salida = ["# Reglamento interno", ""]
    capitulo = None
    for cap, encabezado, lineas in bloques:
        texto = parrafos(lineas)
        if not texto:
            continue
        if cap != capitulo:
            capitulo = cap
            salida += [f"## {cap}", ""]
        salida += [f"### {encabezado}", ""]
        for parrafo in texto:
            # un parrafo que empiece con # se leeria como encabezado
            salida += [parrafo.lstrip("# "), ""]
    return "\n".join(salida)


def main(argumentos):
    if len(argumentos) != 1 or not Path(argumentos[0]).is_file():
        print(__doc__)
        return 2
    bloques = organizar(lineas_utiles(texto_del_pdf(Path(argumentos[0]))))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(a_markdown(bloques), encoding="utf-8")
    numeros = [int(m.group(1)) for _, e, _ in bloques if (m := re.match(r"Artículo (\d+)", e))]
    faltan = sorted(set(range(1, max(numeros, default=0) + 1)) - set(numeros))
    print(f"escrito {SALIDA.relative_to(RAIZ).as_posix()}: {len(numeros)} articulos "
          f"(del 1 al {max(numeros, default=0)}) y {sum(e.startswith('Anexo') for _, e, _ in bloques)} anexos")
    print("articulos no encontrados:", faltan or "ninguno")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
