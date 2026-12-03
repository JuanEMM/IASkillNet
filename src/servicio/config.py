"""Configuracion y secretos del servicio de porteria, leidos del entorno (Bloque 38).

Nada se lee al importar este archivo: sin clave el servicio arranca igual, muestra /docs y
/salud informa "sin clave". Solo fallan las llamadas que necesitan Gemini.
"""
import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuracion: no es secreto, tiene valor por omision."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
