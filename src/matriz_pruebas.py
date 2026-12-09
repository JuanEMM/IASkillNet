"""Mi Matriz de Pruebas: escenarios sobre el servicio de porteria (Bloque 42).

Cada escenario declara la peticion, lo que se espera (segun la ficha o el contrato) y que
requisito o criterio cubre. Se ejecuta con ejecutar_matriz.py. En la extraccion de guias un
doble hace de Gemini: se comprueban el contrato y la validacion por codigo.
"""
from servicio.esquemas import GUIA_EJEMPLO

GUIA_RUT_MALO = GUIA_EJEMPLO.replace("12.345.678-5", "12.345.678-9")  # G-02 de la ficha

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "guia G-01 con RUT y patente correctos",
        "peticion": {"metodo": "POST", "ruta": "/extracciones",
                     "json": {"texto": GUIA_EJEMPLO}},
        "esperado": {
            "estado": 200,
            "contiene": ['"dateInput"', '"valor":"12.345.678-5"', '"valor":"BXKL45"'],
            "no_contiene": ['"requiere_confirmacion":true'],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {}},
        "esperado": {"estado": 422, "contiene": ['"campo":"pregunta"']},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "guia G-02: RUT bien escrito con digito verificador malo",
        "peticion": {"metodo": "POST", "ruta": "/extracciones",
                     "json": {"texto": GUIA_RUT_MALO}},
        "esperado": {
            "estado": 200,
            "contiene": ['"valor":"12.345.678-9","calidad":5,"requiere_confirmacion":true'],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "guia de 2001 caracteres, uno sobre el limite",
        "peticion": {"metodo": "POST", "ruta": "/extracciones",
                     "json": {"texto": "a" * 2001}},
        "esperado": {"estado": 422, "contiene": ["at most 2000 characters"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "dos temas, en mayusculas y con espacios sobrantes",
        "peticion": {"metodo": "POST", "ruta": "/consultas",
                     "json": {"pregunta": "   COMO SE VALIDA LA PATENTE Y QUIEN REGISTRA LA HORA?   "}},
        "esperado": {
            "estado": 200,
            "contiene": ["se validan por codigo", "con su propio reloj"],
            "fuentes": ["procedimiento_ingreso.md", "validacion_datos.md"],
        },
        "cubre": ["RF-03", "RF-04", "CA-04"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "     "}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-03"],
    },
]
