"""Contratos entre los componentes de la cadena, comprobados mientras se ejecuta (Bloque 39).

Los mensajes nombran el componente y los campos, nunca el valor recibido: podria traer un
dato personal o un secreto. Por eso errores.py puede registrarlos. Necesita Pydantic 2.
"""
from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entrego algo distinto de lo que prometio."""


class Fragmento(BaseModel):
    """Lo que entrega recuperar. extra="forbid": un campo de mas o renombrado tambien es error."""

    model_config = ConfigDict(extra="forbid")

    fuente: str
    texto: str


def exigir(tipo, valor, componente):
    """Comprueba que valor cumple el tipo o falla nombrando al culpable."""
    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'valor'}: {e['msg']}"
            for e in error.errors()
        )
        raise ContratoIncumplido(f"{componente} no cumple su contrato: {problemas}") from None
