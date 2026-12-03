"""Eleccion del modelo y su componente de respaldo (Bloque 41).

El respaldo cumple el mismo contrato que la pieza real, se activa solo si alguien lo permite
y siempre se ve en /salud. En este proyecto la pieza real (indice Chroma y Gemini) esta
integrada: deja de estar disponible cuando falta la clave.

    MODELO     PERMITIR_RESPALDO   sin clave
    vacio      0                   "ninguno": el servicio arranca igual y las consultas dan 503
    real       0                   falla a la vista: /salud y las consultas responden 503
    vacio/real 1                   atiende el respaldo
    simulado   no importa          atiende el modelo simulado, con o sin clave

El respaldo no entra por una caida o falta de cuota de Gemini: eso sigue dando 503.
"""
from servicio import config
from servicio.cadena import ModeloSimulado

# El cliente real es servicio_rag.ModeloGemini, en uso desde el Gate 2.
CLIENTE_INTEGRADO = True


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora. El mensaje nombra variables, nunca valores."""


class ModeloReal:
    """La pieza real: Gemini."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por que no se puede usar, o None si se puede."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aun no esta integrado"
        return None

    def generar(self, prompt):
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        import servicio_rag  # crea los clientes de Gemini: solo cuando se usa

        return servicio_rag.ModeloGemini([]).generar(prompt)


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza a la pieza real mientras no esta disponible."""

    nombre = "respaldo"


class SinModelo:
    """Nadie escribio MODELO=real y no hay modelo real: el servicio arranca igual (Bloque 38)."""

    nombre = "ninguno"


def elegir_modelo():
    """Devuelve quien atiende ahora las consultas, o falla a la vista."""
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return ModeloSimulado()
    if pedido != "real":
        raise ModeloNoDisponible("MODELO solo admite real o simulado")
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    if config.real_exigido():
        raise ModeloNoDisponible(motivo)
    return SinModelo()
