"""Construye el indice de Chroma con los documentos de las tres secciones.

    python indexar_corpus.py            muestra que se enviaria, sin enviar nada
    python indexar_corpus.py --enviar   envia el texto a la API de Gemini y gasta cuota

Enviar es una decision aparte: si existe datos/privado/reglamento.md, sale del equipo el
reglamento completo de la empresa.
"""
import sys

from dotenv import load_dotenv

from servicio import config, documentos


def resumen():
    for seccion, nombre in documentos.SECCIONES.items():
        ruta = documentos.ruta_de(seccion).relative_to(config.RAIZ).as_posix()
        print(f"{nombre}: {len(documentos.leer(seccion))} artículos, desde {ruta}")
    fragmentos = documentos.fragmentos()
    caracteres = sum(len(f["texto"]) for f in fragmentos)
    print(f"En total: {len(fragmentos)} fragmentos, {caracteres} caracteres.")


def main(argumentos):
    load_dotenv(config.RAIZ / ".env")
    resumen()
    if "--enviar" not in argumentos:
        print("\nNo se envió nada. Para construir el índice: python indexar_corpus.py --enviar")
        return 0
    if not config.modelo_configurado():
        print("\nFalta GEMINI_API_KEY en el archivo .env (usa .env.example como molde).")
        return 1
    from servicio import rag_real

    total = rag_real.construir_indice()
    print(f"Índice construido en indice/: {total} fragmentos.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
