"""Matriz de Pruebas del servicio de porteria (Bloque 42).

Cada escenario declara la peticion, lo que se espera (segun la ficha o el contrato, no segun
lo que el servicio hace hoy) y que requisito o criterio cubre. Se ejecuta con
ejecutar_matriz.py. Los criterios que necesitan Gemini (CA-01 a CA-03, extraccion) y los que
no se comprueban con una peticion (CA-07 a CA-15) no entran aqui.
"""

LIMITE = "a" * 500
SOBRE_LIMITE = "a" * 501
NFD_CONTINGENCIA = "El modelo no respondió, ¿qué hago?"  # tildes sueltas
CONSULTAS = "/consultas"
NADA = ['"items":[]']

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "quien registra la hora de ingreso",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "Quien registra la hora de ingreso?"}},
        "esperado": {"estado": 200, "contiene": ["con su propio reloj"],
                     "fuentes": ["procedimiento_ingreso.md"]},
        "cubre": ["RF-03", "RF-04", "CA-04"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "ingreso de hoy de un camion que existe",
        "peticion": {"metodo": "GET", "ruta": "/ingresos/BXKL45"},
        "esperado": {"estado": 200, "contiene": ["07:40", "ingreso-0007"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "cuando ingreso un camion, preguntado por la consulta",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "cuándo ingresó el camión BXKL45"}},
        "esperado": {"estado": 200, "contiene": ["ingreso-0007", "07:40"]},
        "cubre": ["RF-03", "RF-04", "CA-04", "CA-05"],
        "hallazgo": {"clasificacion": "limitacion",
                     "decision": "declarada: la recuperacion simulada no tiene el registro de ingresos; CA-05 se comprueba con el indice y el modelo reales"},
    },
    {
        "id": "MP-04",
        "tipo": "valido",
        "escenario": "pregunta legitima que los documentos no cubren",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "Cual es el menu del casino?"}},
        "esperado": {"estado": 200, "contiene": NADA, "fuentes": []},
        "cubre": ["RF-04", "CA-06"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS, "json": {"pregunta": ""}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "patente mal formada",
        "peticion": {"metodo": "GET", "ruta": "/ingresos/BXKL4"},
        "esperado": {"estado": 422, "contiene": ["patente"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "texto de guia demasiado corto",
        "peticion": {"metodo": "POST", "ruta": "/extracciones", "json": {"texto": "hola"}},
        "esperado": {"estado": 422, "contiene": ["texto"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS, "json": {"pregunta": LIMITE}},
        "esperado": {"estado": 200, "contiene": NADA, "fuentes": []},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "pregunta de 501 caracteres",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS, "json": {"pregunta": SOBRE_LIMITE}},
        "esperado": {"estado": 422, "contiene": ["at most 500 characters"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "contingencia con las tildes como signo suelto",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": NFD_CONTINGENCIA}},
        "esperado": {"estado": 200, "contiene": ["ingreso manual de contingencia"],
                     "fuentes": ["contingencia.md"]},
        "cubre": ["RF-04"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "horario del casino, la pregunta exacta de CA-06",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "cuál es el horario del casino de la planta"}},
        "esperado": {"estado": 200, "contiene": NADA, "fuentes": []},
        "cubre": ["RF-04", "CA-06"],
        "hallazgo": {"clasificacion": "defecto",
                     "decision": "corregido: la busqueda simulada exige palabras completas, ya no trozos como hora en horario o rut en ruta"},
    },
    {
        "id": "MP-12",
        "tipo": "borde",
        "escenario": "la palabra ruta, que contiene rut",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "Cual es la ruta del camion?"}},
        "esperado": {"estado": 200, "contiene": NADA, "fuentes": []},
        "cubre": ["RF-04", "CA-06"],
        "hallazgo": {"clasificacion": "defecto",
                     "decision": "corregido: la busqueda simulada exige palabras completas, ya no trozos como hora en horario o rut en ruta"},
    },
    {
        "id": "MP-13",
        "tipo": "borde",
        "escenario": "la palabra hora en una pregunta sobre otro tema",
        "peticion": {"metodo": "POST", "ruta": CONSULTAS,
                     "json": {"pregunta": "A que hora abre el casino?"}},
        "esperado": {"estado": 200, "contiene": NADA, "fuentes": []},
        "cubre": ["RF-04", "CA-06"],
        "hallazgo": {"clasificacion": "limitacion",
                     "decision": "declarada: la recuperacion por palabras no distingue el tema de una pregunta con la palabra hora"},
    },
    {
        "id": "MP-14",
        "tipo": "borde",
        "escenario": "patente con formato valido y sin ingreso hoy",
        "peticion": {"metodo": "GET", "ruta": "/ingresos/ZZZZ99"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-15",
        "tipo": "borde",
        "escenario": "patente en minusculas",
        "peticion": {"metodo": "GET", "ruta": "/ingresos/bxkl45"},
        "esperado": {"estado": 200, "contiene": ["07:40"]},
        "cubre": ["RF-04"],
    },
]
