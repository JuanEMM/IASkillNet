"""Escribe docs/prueba_transferencia.md desde transferencia.py (Bloque 45).

Uso, desde la raiz del repositorio:
    python src/registrar_transferencia.py             # resumen
    python src/registrar_transferencia.py --escribir  # escribe el registro
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import transferencia as t

REGISTRO = Path(__file__).resolve().parents[1] / "docs" / "prueba_transferencia.md"


def huella():
    datos = {"simulada": t.SIMULADA, "lector": t.LECTOR, "pasadas": t.PASADAS,
             "observaciones": t.OBSERVACIONES}
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def cumple(pasada):
    return (pasada["llego_a_respuesta"]
            and pasada["minutos"] <= t.META["minutos"]
            and pasada["preguntas_al_autor"] <= t.META["preguntas"])


def resumen():
    if not t.PASADAS:
        return ["sesion pendiente: todavia no hay pasadas ni observaciones"]
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(f"pasada {p['numero']}: {p['minutos']} min, "
                      f"{p['preguntas_al_autor']} preguntas, {veredicto}")
    estados = [o["estado"] for o in t.OBSERVACIONES]
    lineas.append(f"{len(estados)} observaciones: {estados.count('resuelta')} resueltas, "
                  f"{estados.count('declarada')} declaradas")
    return lineas


def guia_de_la_sesion():
    lineas = ["## Como hacer la sesion con una persona", "",
              "Antes: `git push`, `python src/generar_api_md.py --comprobar` y "
              "`python src/probar_en_frio.py` deben terminar bien.", ""]
    lineas += [f"- {regla}" for regla in t.REGLAS]
    lineas += ["", "| N | Tarea | Como sabe que termino |", "|---|-------|-----------------------|"]
    lineas += [f"| {n} | {tarea} | {fin} |" for n, (tarea, fin) in enumerate(t.TAREAS, 1)]
    return lineas + ["", "Despues se anota en `src/transferencia.py` y se vuelve a generar "
                         "este registro."]


def aviso():
    """Lo primero que debe leer quien abra el registro: de donde salen los datos."""
    if not t.PASADAS:
        return ["**Estado: PENDIENTE.** Todavia no se ha hecho la sesion con otra persona, "
                "asi que no hay resultados que mostrar.", ""]
    if not t.SIMULADA:
        return []
    return ["**SIMULACION.** La hizo un subagente de IA, no una persona. La sesion con un "
            "companero sigue pendiente.", "", *[f"- {nota}" for nota in t.NOTAS], ""]


def tablas():
    lineas = ["## Pasadas", "",
              "| Pasada | Minutos | Preguntas al autor | Resultado |",
              "|--------|---------|--------------------|-----------|"]
    for p in t.PASADAS:
        veredicto = "cumple" if cumple(p) else "no cumple"
        lineas.append(f"| {p['numero']} | {p['minutos']} | {p['preguntas_al_autor']} | {veredicto} |")
    lineas += ["", "## Observaciones", "",
               "| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |",
               "|----|--------|---------|----------|-------|---------|--------|"]
    for o in t.OBSERVACIONES:
        lineas.append(f"| {o['id']} | {o['pasada']} | {o['momento']} | {o['que_paso']} | "
                      f"{o['causa']} | {o['arreglo']} | {o['estado']} |")
    return lineas


def escribir_registro():
    lineas = [
        "# Prueba de transferencia", "",
        f"Fecha del registro: {date.today().isoformat()}",
        f"Lector: {t.LECTOR}",
        f"Meta: llegar a la primera respuesta en {t.META['minutos']} minutos o menos y sin preguntas.",
        f"Huella del registro: {huella()}", "",
    ]
    lineas += aviso()
    if t.PASADAS:
        lineas += tablas() + [""]
    if t.SIMULADA or not t.PASADAS:
        lineas += guia_de_la_sesion()
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print("registro escrito en docs/prueba_transferencia.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
