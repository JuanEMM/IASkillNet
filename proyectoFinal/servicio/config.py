"""Configuracion y secretos, leidos del entorno. Nada se lee al importar: sin clave el servicio
arranca igual, muestra /docs y /salud informa "sin clave".
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_pedido():
    """"real" (Chroma y Gemini, por omision) o "simulado" (busqueda por palabras, sin clave)."""
    return os.environ.get("MODELO") or "real"


def real_exigido():
    """True si alguien escribio MODELO=real."""
    return os.environ.get("MODELO") == "real"


def respaldo_permitido():
    return os.environ.get("PERMITIR_RESPALDO", "0") == "1"


def modelo_configurado():
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def solo_ejemplo():
    """1: ignora datos/privado/ y usa el reglamento corto de ejemplo, todo inventado."""
    return os.environ.get("SOLO_EJEMPLO", "0") == "1"


def carpeta_estado():
    """Donde se guardan las preguntas de la induccion y las respuestas."""
    return Path(os.environ.get("ESTADO_DIR") or RAIZ / "datos" / "estado")


def consola_muestra_texto():
    """La consola muestra preguntas y fragmentos en pantalla, nunca en los registros. En
    produccion queda apagado salvo que se pida."""
    por_omision = "1" if entorno() == "desarrollo" else "0"
    return (os.environ.get("CONSOLA_MUESTRA_TEXTO") or por_omision) == "1"
