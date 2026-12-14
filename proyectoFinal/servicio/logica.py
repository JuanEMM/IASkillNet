"""La funcionalidad, sin nada de HTTP."""
from servicio import cadena, documentos, respaldo, traza
from servicio.config import ConfiguracionIncompleta


def responder(pregunta, seccion=None):
    """Devuelve trace_id, items con su fuente, fuentes y, si no hay respuesta, un mensaje."""
    elegido = respaldo.elegir_modelo()
    trace_id = traza.nuevo_id()
    anotar = traza.anotador(trace_id)
    if elegido in ("simulado", "respaldo"):
        resultado, fuentes = cadena.ejecutar(pregunta, seccion, anotar=anotar)
    elif elegido == "ninguno":
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    else:
        from servicio import rag_real  # crea clientes de Gemini: solo cuando se usa

        resultado, fuentes = cadena.ejecutar(
            pregunta, seccion, modelo=rag_real.ModeloGemini(), buscar=rag_real.buscar, anotar=anotar)
    return {"trace_id": trace_id, "fuentes": fuentes, **resultado}


def secciones():
    articulos = documentos.corpus().values()
    salida = []
    for ident, nombre in documentos.SECCIONES.items():
        propios = [a for a in articulos if a.seccion == ident]
        salida.append({"id": ident, "nombre": nombre, "articulos": len(propios),
                       "ficticio": all(a.ficticio for a in propios)})
    return salida
