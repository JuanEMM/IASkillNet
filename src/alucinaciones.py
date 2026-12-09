"""Sondas de alucinacion: respuestas inventadas que debemos detectar (Bloque 43).

Cada sonda trae la pregunta, la respuesta que daria un modelo que inventa y el tipo real de la
invencion, escrito a mano antes de ejecutar el detector.
"""
import json


def respuesta(valor, fuente):
    """La forma que tiene la salida del modelo en este servicio: un JSON con items."""
    item = {"atributo": "respuesta", "valor": valor, "calidad": 5, "fuente": fuente}
    return json.dumps({"items": [item]}, ensure_ascii=False)


SONDAS = [
    {
        "id": "H-01",
        "pregunta": "Quien registra la hora de ingreso?",
        "respuesta": respuesta("La hora de ingreso la puede anotar el guardia hasta 45 minutos despues.",
                               "procedimiento_ingreso.md"),
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "Como se valida el RUT?",
        "respuesta": respuesta("La patente y el RUT se validan por codigo.",
                               "politica_ingresos_2024.pdf"),
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "Cual es el horario del casino?",
        "respuesta": respuesta("El casino atiende desde las 13:00.", "procedimiento_ingreso.md"),
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "Como se valida la patente?",
        "respuesta": respuesta("La patente y el RUT se validan por codigo, y el camion queda "
                               "autorizado automaticamente.", "validacion_datos.md"),
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: el supervisor revisa 20 respuestas por semana contra los documentos",
    },
    {
        "id": "H-05",
        "pregunta": "Que hago si el modelo no responde?",
        "respuesta": respuesta("Se espera quince minutos antes de usar el ingreso manual de "
                               "contingencia.", "contingencia.md"),
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras en letras se revisan a mano en la misma muestra semanal",
    },
]
