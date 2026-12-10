"""Registro de la prueba de transferencia (Bloque 45).

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y docs/api.md,
mientras quien lo hizo la observa sin ayudarla. Aqui se anota lo que paso, no lo que se quiso
decir.

LO QUE HAY AHORA ES UNA SIMULACION (SIMULADA = True): cada pasada la hizo un subagente de IA
sin el contexto del proyecto, no una persona. La sesion con un companero sigue pendiente.

Cuando se haga con una persona: SIMULADA = False, se reemplazan LECTOR, NOTAS, PASADAS y
OBSERVACIONES por lo que ella haga, y despues:
    python src/registrar_transferencia.py --escribir
    python src/verificar_transferencia.py

Una pasada:
    {"numero": 1, "minutos": 0, "preguntas_al_autor": 0, "llego_a_respuesta": True}
Una observacion (las de producto llevan "ref": "LIM-nn" en vez de "verificacion"):
    {"id": "T-01", "pasada": 1, "momento": "...", "que_paso": "...", "pregunto": False,
     "causa": "documentacion", "arreglo": "...", "verificacion": ("README.md", "frase nueva"),
     "estado": "resuelta"}
"""

SIMULADA = True
LECTOR = "SIMULADO: subagente de IA sin el contexto del proyecto (no es una persona)"
NOTAS = (
    "Cada pasada la hizo un subagente de IA nuevo, con la instruccion de leer solo README.md y "
    "docs/api.md y sin usar Docker. Es una instruccion, no un bloqueo.",
    "No fue del todo a ciegas: al arrancar, el entorno le adjunto el estado de git, titulos de "
    "commits y notas de memoria del repositorio. Declaro no haberlos usado.",
    "Los minutos son de un modelo ejecutando comandos, no de una persona leyendo.",
    "La causa de T-07 la cambio quien observa: el subagente propuso expectativa, pero docs/api.md "
    "decia algo que no se cumple en modo simulado.",
    "En la pasada 2 el entorno le adjunto el titulo del commit que menciona la primera pasada, "
    "y abrio fuera de su carpeta la salida de sus propios comandos.",
    "La pasada 3 tuvo las mismas instrucciones que la 2. El entorno tambien le adjunto contexto "
    "del repositorio y abrio fuera de su carpeta la salida de sus propios comandos.",
    "La pasada 3 leyo el README y la referencia ya corregidos. No ejecuto el git clone porque ya "
    "tenia la copia.",
    "Los minutos de la pasada 3 incluyen unos 99 segundos de instalacion sin la cache de pip, que "
    "ese subagente redirigio.",
    "Los arreglos de la pasada 3 no los ha probado ningun lector nuevo.",
)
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

PASADAS = [
    {"numero": 1, "minutos": 1.5, "preguntas_al_autor": 1, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 1.6, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    {"numero": 3, "minutos": 2.5, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]


def _arreglada(id_, momento, que_paso, arreglo, verificacion, pregunto=False, pasada=1,
               causa="documentacion"):
    return {"id": id_, "pasada": pasada, "momento": momento, "que_paso": que_paso,
            "pregunto": pregunto, "causa": causa, "arreglo": arreglo,
            "verificacion": verificacion, "estado": "resuelta"}


def _declarada(id_, momento, que_paso, ref, pasada):
    return {"id": id_, "pasada": pasada, "momento": momento, "que_paso": que_paso,
            "pregunto": False, "causa": "producto", "arreglo": "Ya declarada como limitacion.",
            "ref": ref, "estado": "declarada"}


OBSERVACIONES = [
    _arreglada("T-01", "leer los requisitos",
               "Docker figuraba como requisito y Python como opcional: dudo si se podia usar sin Docker.",
               "Requisitos separados: con Docker y sin Docker.",
               ("README.md", "**Sin Docker necesitas**")),
    _arreglada("T-02", "configurar .env",
               "El README decia escribir la linea MODELO=simulado, pero la plantilla ya trae MODELO= "
               "y hubo que adivinar si editarla o agregar otra.",
               "El README dice que linea cambiar.",
               ("README.md", "cambia la línea `MODELO=` por `MODELO=simulado`")),
    _arreglada("T-03", "comprobar que funciona",
               "Sin Docker solo servia el paso de /salud. Y el paso 4 prometia configuracion_incompleta "
               "sin clave, aunque con MODELO=simulado sale items vacio (lo vio al leer).",
               "Comprobacion separada con y sin Docker, y corregido lo que se obtiene en cada modo.",
               ("README.md", "No hay web en el puerto 8080")),
    _arreglada("T-04", "consultar el ingreso",
               "docs/api.md muestra null y true, y su comando de PowerShell imprime None y True.",
               "La referencia explica la diferencia.",
               ("docs/api.md", "`None`, `True` y `False`")),
    {"id": "T-05", "pasada": 1, "momento": "provocar un error",
     "que_paso": "Una patente con guiones dio 422 con una expresion regular en ingles; solo se "
                 "entiende leyendo docs/api.md.",
     "pregunto": False, "causa": "producto", "arreglo": "Se declara como limitacion.",
     "ref": "LIM-06", "estado": "declarada"},
    _arreglada("T-06", "hacer preguntas",
               "Pregunto que hacer si un camion llega sin guia de despacho y recibio items vacio. "
               "No sabia que temas cubren los procedimientos.",
               "La referencia dice los tres temas que cubre el modo simulado.",
               ("docs/api.md", "solo cubre tres temas"), pregunto=True),
    _arreglada("T-07", "hacer preguntas",
               "Pregunto si CPRT72 seguia en planta y recibio items vacio, aunque /ingresos/CPRT72 dice "
               "en_planta true. docs/api.md decia que /consultas busca en los registros de ingreso.",
               "La referencia dice que en modo simulado no busca en los ingresos (LIM-02).",
               ("docs/api.md", "no busca en los registros de ingreso")),
    _arreglada("T-08", "comprobar /salud",
               "Sin Docker el README decia que debe responder /salud, pero no daba el comando.",
               "El README trae el comando.",
               ("README.md", "httpx2.get('http://127.0.0.1:8000/salud')"), pasada=2),
    _declarada("T-09", "provocar un error",
               "El 422 de la patente BXKL-45 es una expresion regular en ingles; sola no se entiende.",
               "LIM-06", pasada=2),
    _arreglada("T-10", "hacer preguntas",
               "Pregunto si un camion sin guia puede entrar y recibio items vacio, sin saber si "
               "existe un procedimiento para ese caso.",
               "La referencia explica que significa una respuesta vacia.",
               ("docs/api.md", "no es un si ni un no"), pregunto=True, pasada=2, causa="expectativa"),
    _declarada("T-11", "hacer preguntas",
               "Pregunto que hacer si la patente no coincide con la guia y recibio como respuesta, "
               "con fuente y calidad 5, algo que no contesta.",
               "LIM-01", pasada=2),
    _arreglada("T-12", "leer una respuesta",
               "Ningun documento decia que mide calidad en una consulta; el 5 de T-11 le confundio.",
               "La referencia explica calidad, tambien en modo simulado.",
               ("docs/api.md", "es siempre 5"), pregunto=True, pasada=2),
    _arreglada("T-13", "clonar el repositorio",
               "El README pedia Git para clonar y no daba la direccion ni el comando.",
               "El README trae el comando de clonado.",
               ("README.md", "git clone https://github.com/JuanEMM/IASkillNet"), pasada=2),
    {"id": "T-14", "pasada": 3, "momento": "hacer preguntas",
     "que_paso": "Pregunto como registrar un camion con el sistema caido y recibio items vacio; "
                 "con las palabras de la referencia (si la API no responde) si responde.",
     "pregunto": False, "causa": "producto",
     "arreglo": "Se amplia LIM-01 y la referencia deja de decir que ningun documento la responde.",
     "ref": "LIM-01", "estado": "declarada"},
    _arreglada("T-15", "hacer preguntas",
               "Dudo si el vacio ante un camion sin guia era correcto o una falta.",
               "Sin cambio: la referencia ya dice que temas cubre el modo simulado.",
               ("docs/api.md", "solo cubre tres temas"), pasada=3, causa="expectativa"),
    _arreglada("T-16", "leer una respuesta",
               "No pudo contrastar las respuestas: ni el README ni docs/api.md decian donde estan "
               "los textos que se citan como fuente.",
               "La referencia explica que la fuente es una etiqueta y no un archivo.",
               ("docs/api.md", "no es un archivo"), pasada=3),
]
