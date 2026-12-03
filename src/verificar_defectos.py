"""Introduce un defecto en una copia del proyecto y comprueba si una prueba lo ve (Bloque 39).

Uso:
  python src/verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA
ARCHIVO y PRUEBA son rutas desde la raiz del repositorio. Tu codigo no se modifica.
Termina con 0 si el defecto se detecta, 1 si no y 2 si el pedido no se puede probar.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# ni el entorno virtual ni el .env con las claves van a la copia
IGNORAR = shutil.ignore_patterns(
    "__pycache__", ".pytest_cache", ".git", "venv", ".venv", ".env", "practica_revision"
)


def main(archivo, viejo, nuevo, prueba):
    origen = RAIZ / archivo
    if not origen.is_file() or not (RAIZ / prueba).exists():
        print("ERROR no existe el archivo o la prueba indicada")
        return 2
    veces = origen.read_text(encoding="utf-8").count(viejo)
    if veces != 1:
        print(f"ERROR el texto aparece {veces} veces en {archivo}; "
              "usa un fragmento que aparezca exactamente una vez")
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "copia"
        shutil.copytree(RAIZ, copia, ignore=IGNORAR)
        destino = copia / archivo
        texto = destino.read_text(encoding="utf-8")
        destino.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "-m", "pytest", prueba, "-q", "--tb=no"],
            cwd=copia, capture_output=True, text=True,
        )
    fallan = re.findall(r"^FAILED (\S+)", r.stdout, re.MULTILINE)
    print(f"defecto en {archivo}: {viejo!r} -> {nuevo!r}")
    if fallan:
        print(f"DETECTADO: fallan {len(fallan)} prueba(s) de {prueba}")
        for nombre in fallan:
            print("  ", nombre.split("::")[-1])
        return 0
    if r.returncode != 0:
        print("ERROR pytest no pudo ejecutar las pruebas con ese cambio: revisa que el codigo compile")
        return 2
    print(f"NO DETECTADO: todas las pruebas de {prueba} siguen pasando")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
