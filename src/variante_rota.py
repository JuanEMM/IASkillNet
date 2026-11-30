"""Variante rota a proposito: el servicio olvida el campo "fuentes".

Uso, desde la misma carpeta que criterios_demo.py:
    python variante_rota.py
Debe terminar con "1 de 4 criterios cumplidos".
"""
import criterios_demo as cd


def consultar_roto(pregunta):
    return {"respuesta": "Tienes 30 dias desde la compra para devolver."}


cd.consultar = consultar_roto
cd.ejecutar(cd.CRITERIOS)
