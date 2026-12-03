"""Escenarios de extremo a extremo del servicio de porteria (Bloque 40).

Cada uno es una pregunta y lo que se espera de la respuesta, escrito antes de ejecutar.
Los usa src/ejecutar_escenarios.py contra la composicion levantada con MODELO=simulado.
"fuentes" no se escribe en los escenarios de error: una respuesta de error no cita documentos.
"""

LARGA = "a" * 600

INGRESO = ["procedimiento_ingreso.md"]
VALIDACION = ["validacion_datos.md"]
CONTINGENCIA = ["contingencia.md"]
NADA = ['"items":[]']

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "quien registra la hora",
        "pregunta": "Quien registra la hora de ingreso?",
        "estado": 200,
        "contiene": ["con su propio reloj"],
        "fuentes": INGRESO,
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "como se valida el RUT",
        "pregunta": "Como se valida el RUT?",
        "estado": 200,
        "contiene": ["se validan por codigo"],
        "fuentes": VALIDACION,
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "COMO SE VALIDA LA PATENTE",
        "estado": 200,
        "contiene": ["se validan por codigo"],
        "fuentes": VALIDACION,
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "la API no esta respondiendo",
        "pregunta": "¿Qué hago si la API no está respondiendo?",
        "estado": 200,
        "contiene": ["ingreso manual de contingencia"],
        "fuentes": CONTINGENCIA,
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "el modelo no respondio, en pasado",
        "pregunta": "El modelo no respondió, ¿qué hago?",
        "estado": 200,
        "contiene": ["ingreso manual de contingencia"],
        "fuentes": CONTINGENCIA,
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   contingencia   ",
        "estado": 200,
        "contiene": ["ingreso manual de contingencia"],
        "fuentes": CONTINGENCIA,
    },
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "una pregunta sobre dos temas",
        "pregunta": "Como se valida la patente y quien registra la hora?",
        "estado": 200,
        "contiene": ["se validan por codigo", "con su propio reloj"],
        "fuentes": INGRESO + VALIDACION,
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "tema que el manual no cubre",
        "pregunta": "Cual es el menu del casino?",
        "estado": 200,
        "contiene": NADA,
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "ubicacion de un camion por el chat",
        "pregunta": "Donde esta el camion BXKL45?",
        "estado": 200,
        "contiene": NADA,
        "fuentes": [],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "validar la patente, sin hablar de la hora",
        "pregunta": "Como se valida la patente de un camion?",
        "estado": 200,
        "contiene": ["se validan por codigo"],
        "no_contiene": ["reloj"],
        "fuentes": VALIDACION,
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["at most 500 characters"],
    },
    # controles: preguntas escritas despues de ajustar, con otras palabras
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "hora que queda anotada",
        "pregunta": "A que hora queda anotada la llegada?",
        "estado": 200,
        "contiene": ["con su propio reloj"],
        "fuentes": INGRESO,
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "las placas, en vez de patentes",
        "pregunta": "Como se revisan las placas?",
        "estado": 200,
        "contiene": ["se validan por codigo"],
        "fuentes": VALIDACION,
    },
]
