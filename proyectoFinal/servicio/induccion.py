"""Induccion: el modelo propone preguntas y una persona decide si se publican.

    proponer -> comprobar -> supervisar (interrupt) -> publicar

Grafo de LangGraph con aprobacion humana. Nada llega al trabajador sin que alguien lo apruebe.
"""
import random
import re
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from servicio import almacen, cadena, documentos, fundamentacion, respaldo, traza

SENALES = ("debe", "deberá", "prohib", "derecho", "tendrá", "podrá", "obligad", "corresponde")


class Estado(TypedDict, total=False):
    trace_id: str
    articulo_id: str
    propuesta: dict
    origen: str
    pregunta_id: str
    resultado: str
    motivo: str


def _completa(oracion):
    """Descarta los pedazos que dejan las abreviaturas, como "(R.E." """
    return (oracion[0].isupper() and oracion.endswith(".") and oracion.count("(") == oracion.count(")")
            and not re.search(r"\b[A-Z]\.$", oracion))


def _oraciones_utiles(articulo):
    return [o for o in cadena.oraciones(" ".join(articulo.texto.split()))
            if 40 <= len(o) <= 260 and _completa(o)
            and (any(s in o.lower() for s in SENALES) or any(c.isdigit() for c in o))]


def articulo_al_azar(seccion):
    """Un articulo con algo que preguntar y que todavia no tenga pregunta."""
    usados = {p["articulo_id"] for p in almacen.preguntas() if p["estado"] != "descartada"}
    candidatos = [a for a in documentos.corpus().values()
                  if a.seccion == seccion and _oraciones_utiles(a)]
    libres = [a for a in candidatos if a.id not in usados] or candidatos
    return random.choice(libres) if libres else None


def _propuesta_simulada(articulo):
    """Sin modelo: la alternativa correcta es una oracion del articulo y las otras dos son de
    otros articulos. Es mecanica, y por eso queda marcada como simulada."""
    correcta = _oraciones_utiles(articulo)[0]
    ajenas = [o for a in documentos.corpus().values()
              if a.seccion == articulo.seccion and a.id != articulo.id
              for o in _oraciones_utiles(a)[:1] if o != correcta]
    if len(ajenas) < 2:
        return None
    opciones = [correcta, *random.sample(ajenas, 2)]
    random.shuffle(opciones)
    return {
        "pregunta": f"Según el {articulo.referencia.lower()} ({articulo.titulo}), "
                    "¿cuál de estas afirmaciones corresponde?",
        "opciones": opciones,
        "correcta": opciones.index(correcta),
        "explicacion": correcta,
    }


def proponer(estado: Estado):
    if estado.get("propuesta"):  # se esta retomando una pregunta ya propuesta
        return {}
    anotar = traza.anotador(estado["trace_id"])
    articulo = documentos.corpus()[estado["articulo_id"]]
    modelo = respaldo.elegir_modelo()
    anotar("articulo_elegido", fuentes=[articulo.id], texto=articulo.texto[:400])
    if modelo in ("simulado", "respaldo"):
        propuesta, origen = _propuesta_simulada(articulo), "simulado"
    else:
        from servicio import rag_real

        propuesta, origen = rag_real.proponer_pregunta(articulo), "gemini"
    anotar("pregunta_propuesta", nombre=origen, texto=(propuesta or {}).get("pregunta"))
    return {"propuesta": propuesta or {}, "origen": origen}


def problemas(propuesta, articulo):
    """Lo que impide publicar la propuesta; vacia si esta bien."""
    malos = []
    opciones = propuesta.get("opciones") or []
    if len(propuesta.get("pregunta", "")) < 15:
        malos.append("pregunta muy corta")
    if len(opciones) != 3 or len({o.strip().lower() for o in opciones}) != 3:
        malos.append("deben ser tres alternativas distintas")
    elif propuesta.get("correcta") not in (0, 1, 2):
        malos.append("no indica cual es correcta")
    else:
        apoyo = fundamentacion.cifras(f"{articulo.referencia} {articulo.titulo} {articulo.texto}")
        dicho = f"{opciones[propuesta['correcta']]} {propuesta.get('explicacion', '')}"
        if fundamentacion.cifras(dicho) - apoyo:
            malos.append("usa una cifra que no esta en el articulo")
    if not propuesta.get("explicacion"):
        malos.append("sin explicacion")
    return malos


def comprobar(estado: Estado):
    articulo = documentos.corpus()[estado["articulo_id"]]
    malos = problemas(estado.get("propuesta") or {}, articulo)
    traza.anotador(estado["trace_id"])(
        "verificacion_de_respaldo", resultado="bloqueada" if malos else "respaldada", codigos=malos)
    return {"resultado": "descartada", "motivo": "; ".join(malos)} if malos else {"resultado": "pendiente"}


def supervisar(estado: Estado):
    decision = interrupt({"articulo_id": estado["articulo_id"], "propuesta": estado["propuesta"]})
    return {"resultado": "aprobada" if decision else "descartada"}


def publicar(estado: Estado):
    almacen.actualizar(estado["pregunta_id"], estado=estado["resultado"])
    traza.anotador(estado["trace_id"])("decision_de_la_persona", resultado=estado["resultado"])
    return {}


_grafo = StateGraph(Estado)
_grafo.add_node("proponer", proponer)
_grafo.add_node("comprobar", comprobar)
_grafo.add_node("supervisar", supervisar)
_grafo.add_node("publicar", publicar)
_grafo.add_edge(START, "proponer")
_grafo.add_edge("proponer", "comprobar")
_grafo.add_conditional_edges("comprobar", lambda e: END if e["resultado"] == "descartada" else "supervisar")
_grafo.add_edge("supervisar", "publicar")
_grafo.add_edge("publicar", END)
grafo = _grafo.compile(checkpointer=InMemorySaver())


def _hilo(ident):
    return {"configurable": {"thread_id": ident}}


def generar(seccion):
    """Propone una pregunta y la deja pendiente de aprobacion. Devuelve (pregunta, motivo)."""
    articulo = articulo_al_azar(seccion)
    if articulo is None:
        return None, "la seccion no tiene articulos con algo que preguntar"
    trace_id = traza.nuevo_id()
    estado = {"trace_id": trace_id, "articulo_id": articulo.id}
    borrador = almacen.agregar({"seccion": seccion, "articulo_id": articulo.id, "estado": "generando"})
    estado["pregunta_id"] = borrador["id"]
    final = grafo.invoke(estado, _hilo(borrador["id"]))
    if final.get("resultado") == "descartada":
        almacen.actualizar(borrador["id"], estado="descartada", motivo=final["motivo"])
        return None, final["motivo"]
    guardada = almacen.actualizar(borrador["id"], estado="pendiente", origen=final["origen"],
                                  **final["propuesta"])
    traza.anotador(trace_id)("esperando_aprobacion", fuentes=[articulo.id])
    return guardada, None


def decidir(pregunta_id, aprobar):
    """Retoma el grafo detenido en el interrupt. Devuelve la pregunta, o None si no esta pendiente."""
    guardada = almacen.pregunta(pregunta_id)
    if guardada is None or guardada["estado"] != "pendiente":
        return None
    hilo = _hilo(pregunta_id)
    if not grafo.get_state(hilo).next:  # el servicio se reinicio: se rehace hasta el interrupt
        grafo.invoke({
            "trace_id": traza.nuevo_id(), "articulo_id": guardada["articulo_id"],
            "pregunta_id": pregunta_id, "origen": guardada.get("origen", "simulado"),
            "propuesta": {k: guardada[k] for k in ("pregunta", "opciones", "correcta", "explicacion")},
        }, hilo)
    grafo.invoke(Command(resume=aprobar), hilo)
    return almacen.pregunta(pregunta_id)
