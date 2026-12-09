"""Ejemplos que ilustran la API (Bloque 45). Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la documentacion es la que el
servicio devuelve, no una que se escribio a mano.

- "entorno": variables distintas de las base (modo simulado y sin clave).
- "doble": True cuando un doble hace de Gemini en la extraccion; sin el, necesita clave.
"""
from servicio.esquemas import GUIA_EJEMPLO

GUIA_RUT_MALO = GUIA_EJEMPLO.replace("12.345.678-5", "12.345.678-9")

EJEMPLOS = [
    {"id": "E-01", "titulo": "El servicio esta listo",
     "metodo": "GET", "ruta": "/salud"},
    {"id": "E-02", "titulo": "Se pidio el modelo real y no hay clave",
     "metodo": "GET", "ruta": "/salud", "entorno": {"MODELO": "real"}},
    {"id": "E-03", "titulo": "Una pregunta que los procedimientos responden",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "Quien registra la hora de ingreso?"}},
    {"id": "E-04", "titulo": "Una pregunta que los documentos no cubren (items vacio)",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "Cual es el menu del casino?"}},
    {"id": "E-05", "titulo": "Falta el campo pregunta",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"question": "quien registra la hora"}},
    {"id": "E-06", "titulo": "Sin clave y sin modo simulado",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "Quien registra la hora de ingreso?"}, "entorno": {"MODELO": ""}},
    {"id": "E-07", "titulo": "Una guia con RUT y patente correctos",
     "metodo": "POST", "ruta": "/extracciones", "json": {"texto": GUIA_EJEMPLO}, "doble": True},
    {"id": "E-08", "titulo": "Un RUT con digito verificador malo pide confirmacion",
     "metodo": "POST", "ruta": "/extracciones", "json": {"texto": GUIA_RUT_MALO}, "doble": True},
    {"id": "E-09", "titulo": "Un texto demasiado corto para ser una guia",
     "metodo": "POST", "ruta": "/extracciones", "json": {"texto": "hola"}},
    {"id": "E-10", "titulo": "Extraer sin clave",
     "metodo": "POST", "ruta": "/extracciones", "json": {"texto": GUIA_EJEMPLO}},
    {"id": "E-11", "titulo": "Un camion que ingreso hoy",
     "metodo": "GET", "ruta": "/ingresos/BXKL45"},
    {"id": "E-12", "titulo": "Una patente valida sin ingreso hoy",
     "metodo": "GET", "ruta": "/ingresos/ZZZZ99"},
    {"id": "E-13", "titulo": "Una patente mal formada",
     "metodo": "GET", "ruta": "/ingresos/1234"},
]
