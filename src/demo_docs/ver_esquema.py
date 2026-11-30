"""Muestra el esquema JSON del modelo Consulta de main_v3 (Bloque 35, leccion 2).

Uso, desde src/demo_docs/:
    python ver_esquema.py
"""
import json

from fastapi.testclient import TestClient

from main_v3 import app

esquemas = (
    TestClient(app).get("/openapi.json").json()["components"]["schemas"]
)
print(json.dumps(esquemas["Consulta"], indent=2, ensure_ascii=False))
