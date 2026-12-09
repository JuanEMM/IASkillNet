"""Ejecuta una Matriz de Pruebas y deja el resultado en un registro (Bloque 42).

Uso, desde la raiz del repositorio:
    python src/ejecutar_matriz.py [--matriz matriz_pruebas]
                                  [--url http://127.0.0.1:8000]
                                  [--escribir]
Sin --url usa la aplicacion en memoria con el modelo simulado: no necesita servicio, red ni
clave. En la extraccion de guias un doble hace de Gemini: se prueban el contrato y la
validacion por codigo, no la calidad del modelo. Para ejecutarla en memoria con el modelo real hay que escribir MODELO=real.
"""

import hashlib
import importlib
import json
import logging
import os
import re
import sys
import time
from datetime import date
from pathlib import Path
from types import SimpleNamespace

RAIZ = Path(__file__).resolve().parents[1]
CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")


def cargar(nombre="matriz_pruebas"):
    """Importa el modulo que define MATRIZ."""
    return importlib.import_module(nombre).MATRIZ


def registro_de(nombre):
    return RAIZ / "docs" / f"{nombre}.md"


class ExtractorSimulado:
    """Hace de Gemini en la extraccion: lee de la guia el RUT y la patente, sin red ni clave."""

    PATRONES = (("rut", r"RUT ([\d.]+-[\dkK])"), ("patente", r"Patente: ([A-Z0-9]+)"))

    def invoke(self, prompt):
        guia = re.search(r"<guia>\n(.*)\n</guia>", prompt, re.S).group(1)
        items = []
        for atributo, patron in self.PATRONES:
            hallado = re.search(patron, guia)
            if hallado:
                items.append({"atributo": atributo, "valor": hallado.group(1), "calidad": 5})
        return SimpleNamespace(text=json.dumps({"items": items}), usage_metadata=None)


def abrir_cliente(url=None):
    """Devuelve un cliente con .request(), en memoria o por red."""
    if url:
        import httpx2

        return httpx2.Client(base_url=url, timeout=10)
    # antes de importar la app: asi el .env no la deja llamando a Gemini
    if not os.environ.get("MODELO"):  # vacia tambien significa "real" para el servicio
        os.environ["MODELO"] = "simulado"
    from fastapi.testclient import TestClient

    from servicio import logica
    from servicio.main import app

    if os.environ["MODELO"] == "simulado":
        logica._extractor = (ExtractorSimulado(), "")
    logging.getLogger("servicio_porteria").disabled = True
    return TestClient(app)


def motivos_de_falla(esperado, respuesta):
    """Devuelve por que no se cumple lo esperado (vacia: cumple)."""
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {esperado['estado']}"
        )
    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")
    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debia aparecer {texto!r}")
    if "fuentes" in esperado:
        try:
            fuentes = respuesta.json().get("fuentes")
        except ValueError:
            fuentes = None
        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, "
                f"se esperaba {esperado['fuentes']}"
            )
    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve su resultado."""
    resultados = []
    for e in matriz:
        p = e["peticion"]
        inicio = time.perf_counter()
        try:
            r = cliente.request(p["metodo"], p["ruta"], json=p.get("json"))
            motivos = motivos_de_falla(e["esperado"], r)
            estado = r.status_code
        except Exception as error:  # fallo el entorno, no el servicio
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "tipo": e["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": "PASA" if not motivos else "FALLA",
                "motivos": motivos,
                "hallazgo": e.get("hallazgo"),
            }
        )
    return resultados


def huella(matriz):
    """Identifica la matriz: cambia si cambia cualquier escenario."""
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def resumen(resultados):
    pasan = sum(1 for r in resultados if r["resultado"] == "PASA")
    return pasan, len(resultados)


def imprimir(resultados):
    for r in resultados:
        print(
            f"{r['resultado']:5} {r['id']} {r['tipo']:8} "
            f"{r['estado']:3} {r['ms']:4} ms"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    pasan, total = resumen(resultados)
    print(f"\nEscenarios: {pasan} de {total} cumplidos")


def describir_peticion(p):
    cuerpo = ""
    if "json" in p:
        cuerpo = " " + json.dumps(p["json"], ensure_ascii=False)
    texto = f"{p['metodo']} {p['ruta']}{cuerpo}"
    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(e):
    partes = [str(e["estado"])]
    for texto in e.get("contiene", []):
        partes.append(f"contiene {texto!r}")
    if "fuentes" in e:
        partes.append(f"fuentes {e['fuentes']}")
    return "; ".join(partes)


def escribir_registro(resultados, matriz, ruta):
    pasan, total = resumen(resultados)
    por_id = {e["id"]: e for e in matriz}
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre "
        "| Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in resultados:
        e = por_id[r["id"]]
        h = r["hallazgo"]
        hallazgo = ""
        if h:
            hallazgo = f"{h['clasificacion']}: {h['decision']}"
        lineas.append(
            f"| {r['id']} | {r['tipo']} | {e['escenario']} "
            f"| `{describir_peticion(e['peticion'])}` "
            f"| {describir_esperado(e['esperado'])} "
            f"| {', '.join(e['cubre'])} "
            f"| {r['resultado']} | {hallazgo} |"
        )
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def valor(argumentos, opcion, por_omision=None):
    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]
    return por_omision


def main(argumentos):
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(valor(argumentos, "--url"))
    resultados = ejecutar(cliente, matriz)
    imprimir(resultados)
    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        escribir_registro(resultados, matriz, ruta)
        print(f"Registro escrito en {ruta.relative_to(RAIZ).as_posix()}")
    pasan, total = resumen(resultados)
    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
