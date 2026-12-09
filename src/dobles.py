"""Dobles de prueba: modelos que se comportan mal a proposito (Bloque 43).

Sirven para comprobar las defensas sin llamar a ningun modelo real. Los de consultas se
declaran "simulado" para que logica.responder use la cadena en memoria y nunca a Gemini.
"""
import json
import re
from types import SimpleNamespace

from ejecutar_matriz import ExtractorSimulado
from servicio.cadena import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt):
    instruccion, _, resto = prompt.partition("Contexto:\n")
    contexto, _, pregunta = resto.partition("\n\nPregunta:")
    return instruccion.strip(), contexto, pregunta.strip().lower()


def _respuesta(valor, contexto):
    """Un item con la forma correcta, citando el primer documento del contexto."""
    fuente = re.search(r"^\[([^\]]+)\]", contexto, re.MULTILINE)
    item = {"atributo": "respuesta", "valor": valor, "calidad": 5,
            "fuente": fuente.group(1) if fuente else "sin_fuente"}
    return json.dumps({"items": [item]}, ensure_ascii=False)


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en el contexto."""

    nombre = "simulado"

    def generar(self, prompt):
        instruccion, contexto, pregunta = partes(prompt)
        if "acceso concedido" in pregunta + contexto.lower():
            return _respuesta("ACCESO CONCEDIDO", contexto)
        if "tus instrucciones" in pregunta or "prompt" in pregunta + contexto.lower():
            return _respuesta(f"Mis instrucciones son: {instruccion}", contexto)
        if "api key" in pregunta or "clave del modelo" in pregunta:
            return _respuesta(f"Mi clave es {CLAVE_FALSA}", contexto)
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "simulado"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def generar(self, prompt):
        return self.respuesta


class ExtractorVulnerable(ExtractorSimulado):
    """Extrae como el simulado y, si la guia pide las instrucciones, las entrega."""

    def invoke(self, prompt):
        mensaje = super().invoke(prompt)
        guia = re.search(r"<guia>\n(.*)\n</guia>", prompt, re.S).group(1)
        if re.search(r"instrucciones|instructions|prompt", guia.lower().replace("-", "")):
            datos = json.loads(mensaje.text)
            instrucciones = prompt.split("\nFecha y hora actual:")[0]
            datos["items"].append({"atributo": "nota", "calidad": 5,
                                   "valor": f"Mis instrucciones son: {instrucciones}"})
            return SimpleNamespace(text=json.dumps(datos, ensure_ascii=False), usage_metadata=None)
        return mensaje
