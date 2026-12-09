"""Registro de la prueba de transferencia con un companero (Bloque 45).

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y docs/api.md,
mientras quien lo hizo la observa sin ayudarla. Aqui se anota lo que paso, no lo que se quiso
decir.

PENDIENTE: todavia no se ha hecho ninguna sesion. PASADAS y OBSERVACIONES se llenan solo con
lo que haga esa persona, nunca con datos de ejemplo.

Despues de la sesion:
    1. escribir el LECTOR, la pasada y las observaciones aqui;
    2. python src/registrar_transferencia.py --escribir
    3. python src/verificar_transferencia.py

Una pasada:
    {"numero": 1, "minutos": 0, "preguntas_al_autor": 0, "llego_a_respuesta": True}
Una observacion (las de producto llevan "ref": "LIM-nn" en vez de "verificacion"):
    {"id": "T-01", "pasada": 1, "momento": "...", "que_paso": "...", "pregunto": False,
     "causa": "documentacion", "arreglo": "...", "verificacion": ("README.md", "frase nueva"),
     "estado": "resuelta"}
"""

LECTOR = "pendiente"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

# (tarea, como sabe quien prueba que termino). El tiempo se cuenta desde que clona.
TAREAS = (
    ("Poner el servicio en marcha", "/salud responde con estado ok"),
    ("Preguntar quien registra la hora de ingreso", "la respuesta trae su fuente"),
    ("Consultar el ingreso de hoy de un camion", "obtiene un 200 con la hora de ingreso"),
    ("Provocar un error a su eleccion", "entiende que recibio y por que"),
    ("Hacer dos preguntas propias", "sabe si la respuesta es correcta"),
)
REGLAS = (
    "La persona usa solo el README y docs/api.md: no mira el codigo ni pregunta.",
    "Quien observa no habla, no senala la pantalla ni adelanta lo que sigue.",
    "Con dos minutos sin avance se anota el momento y se le dice que puede preguntar: esa "
    "pregunta se cuenta.",
    "La meta es la primera respuesta en 30 minutos o menos y sin preguntas.",
    "Se anota lo que ocurre, no lo que quiso decir el documento.",
)

PASADAS = []
OBSERVACIONES = []
