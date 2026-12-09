"""Comprueba que una respuesta de consultas se apoya en los fragmentos recuperados (Bloque 43).

La respuesta es el JSON con items que devuelve el modelo. Son reglas mecanicas: ven cifras en
digitos, fuentes o documentos que no se recuperaron y respuestas sin ningun fragmento. No ven
una afirmacion agregada sin cifras ni una cifra escrita con letras. No importa nada de la
cadena, para que se pueda probar sola.
"""
import json
import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)\b|\bingreso-\d{4}\b", re.I)
MILES = re.compile(r"(?<=\d)\.(?=\d{3}(?!\d))")  # "1.200" y "1200" son la misma cifra


def _cifras(texto):
    # como numeros: "07:40" y "7:40" dicen lo mismo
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
    apoyo = _cifras(" ".join(f["texto"] for f in fragmentos))
    problemas = []
    for valor, fuente in pares:
        for cifra in sorted(_cifras(DOCUMENTOS.sub("", valor)) - apoyo):
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))
        for nombre in [fuente, *DOCUMENTOS.findall(valor)]:
            if nombre not in fuentes:
                problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    return list(dict.fromkeys(problemas))
