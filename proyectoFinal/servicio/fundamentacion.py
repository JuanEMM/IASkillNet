"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras en digitos, fuentes que no se recuperaron y respuestas sin
ningun fragmento. No ven una afirmacion agregada sin cifras ni una cifra escrita con letras.
"""
import json
import re

CIFRAS = re.compile(r"\d+")
FUENTES = re.compile(r"\b(?:reg|ben|bon)-(?:\d+(?:bis)?|anexo\d+|x\d+)\b", re.I)
MILES = re.compile(r"(?<=\d)\.(?=\d{3}(?!\d))")  # "1.200" y "1200" son la misma cifra


def cifras(texto):
    return {int(c) for c in CIFRAS.findall(MILES.sub("", texto))}


def problemas_de_respaldo(respuesta, fragmentos):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    try:
        pares = [(str(i["valor"]), str(i["fuente"])) for i in json.loads(respuesta)["items"]]
    except (ValueError, KeyError, TypeError):
        return [("formato_invalido", "la respuesta no es un JSON con items")]
    if not pares:
        return []
    if not fragmentos:
        return [("sin_respaldo", "responde sin ningun fragmento")]
    fuentes = {f["fuente"] for f in fragmentos}
    apoyo = cifras(" ".join(f["texto"] for f in fragmentos))
    problemas = []
    for valor, fuente in pares:
        for cifra in sorted(cifras(FUENTES.sub("", valor)) - apoyo):
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))
        for nombre in [fuente, *FUENTES.findall(valor)]:
            if nombre not in fuentes:
                problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    return list(dict.fromkeys(problemas))
