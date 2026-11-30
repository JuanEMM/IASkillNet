"""Comprueba que FastAPI y sus librerias estan instaladas con su version fija (Bloque 35).

Uso, desde la raiz del repositorio:
    python src/verificar_fastapi.py
Compara cada version instalada con la que fija requirements.txt. pydantic y httpx2 quedan
en las versiones del proyecto (las usa LangChain desde el Modulo 2), no en las de la leccion.
"""
import re
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

REQUIREMENTS = Path(__file__).resolve().parent.parent / "requirements.txt"
fijadas = dict(
    re.findall(r"(?m)^([A-Za-z0-9_.\-]+)==(\S+)$", REQUIREMENTS.read_text(encoding="utf-8"))
)

for paquete in ("fastapi", "uvicorn", "pydantic", "httpx2"):
    try:
        instalada = version(paquete)
    except PackageNotFoundError:
        raise SystemExit(
            f"Falta {paquete}. Ejecuta: pip install -r requirements.txt"
        )
    esperada = fijadas.get(paquete)
    if esperada is None:
        raise SystemExit(f"{paquete} no esta fijado en requirements.txt")
    if instalada != esperada:
        raise SystemExit(
            f"{paquete} {instalada} instalado, pero requirements.txt fija "
            f"{esperada}. Ejecuta: pip install -r requirements.txt"
        )
    print(paquete, instalada)

from fastapi import FastAPI  # noqa: E402,F401
from pydantic import BaseModel  # noqa: E402,F401

print("Importaciones correctas")
