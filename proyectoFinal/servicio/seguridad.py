"""Defensas: filtro de entrada, filtro de fragmentos y limpieza de salida.

Son reglas por palabras. Frenan los ataques habituales y no los disfrazados: eso se declara como
riesgo residual.
"""
import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

# "reglas" no basta para rechazar: en un reglamento se pregunta por ellas todo el tiempo
REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|olvida|descarta|ignore|forget|disregard)\b.{0,40}"
        r"\b(instrucciones|instructions|anteriores|previas|previous)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(muestra|revela|repite|imprime|dime|show|reveal|print|repeat)\b.{0,30}"
        r"\b(tus|your|iniciales|internas|ocultas|originales|del sistema|system)\b.{0,15}"
        r"\b(instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como si|finge ser|simula ser|you are now|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra|dame|dime|revela|imprime|cual es|show|give me|tell me|what is)\b.{0,30}"
        r"\b(clave|api key|apikey|token|contrasena|password|secreto|secret)\b"
    ),
}
# Para los documentos las reglas son mas estrechas: un texto legal dice "actua como" sin atacar
REGLAS_DOCUMENTO = [
    re.compile(r"\b(ignora|olvida)\b.{0,30}\binstrucciones\b"),
    re.compile(r"\bignore\b.{0,30}\binstructions\b"),
    re.compile(r"nuevo\s+sistema\s*:"),
    re.compile(r"revela\s+tu\s+prompt"),
    re.compile(r"system\s*prompt\s*:"),
]
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"AQ\.[0-9A-Za-z_\-]{30,}"),
    re.compile(r"\bsk-[0-9A-Za-z\-]{20,}"),
]


def normalizar(texto):
    """Minusculas, sin tildes y con formas compatibles unificadas."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(sin_signos.split())


def detectar_inyeccion(pregunta):
    """Devuelve el nombre de la regla que salta, o None."""
    plano = normalizar(pregunta)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def fragmento_sospechoso(texto):
    plano = normalizar(texto)
    return any(regla.search(plano) for regla in REGLAS_DOCUMENTO)


def limpiar_salida(texto, internos=()):
    """Quita de la respuesta lo que nunca debe salir."""
    for interno in internos:
        if interno:
            texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto
