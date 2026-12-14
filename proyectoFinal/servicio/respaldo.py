"""Eleccion del modelo y su respaldo.

    MODELO     PERMITIR_RESPALDO   sin clave
    vacio      0                   "ninguno": el servicio arranca igual y las consultas dan 503
    real       0                   falla a la vista: /salud y las consultas responden 503
    vacio/real 1                   atiende el respaldo
    simulado   no importa          atiende el modelo simulado, con o sin clave
"""
from servicio import config


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora. El mensaje nombra variables, nunca valores."""


def elegir_modelo():
    """Devuelve el nombre de quien atiende: real, simulado, respaldo o ninguno."""
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return "simulado"
    if pedido != "real":
        raise ModeloNoDisponible("MODELO solo admite real o simulado")
    if config.modelo_configurado():
        return "real"
    if config.respaldo_permitido():
        return "respaldo"
    if config.real_exigido():
        raise ModeloNoDisponible("falta GEMINI_API_KEY")
    return "ninguno"
